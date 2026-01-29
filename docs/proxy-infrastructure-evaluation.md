# Proxy Infrastructure for Scalable Data Mining

## 1. Executive Summary

MintMine's current architecture relies on Reddit's public `.json` endpoints, which are highly performant but rate-limited by IP address (approximately 50-60 requests per minute).

With the introduction of **Conversation Mode** (4x query expansion) and **Accurate Time Filtering** (3x pagination depth), a single user search can generate 12+ API requests. This means as few as **5 concurrent users** can trigger rate limits, blocking the application for everyone sharing the server's IP.

To scale beyond this limit without violating Reddit's authenticated API terms or incurring massive latency, we must implement **Residential Proxy Rotation**.

## 2. What is Proxy Support?

Proxy support involves routing your outgoing network requests through an intermediary server before they reach the target (Reddit).

### How It Works

1. **Request**: MintMine sends a request to a Proxy Gateway (e.g., `gate.smartproxy.com:7000`).
2. **Rotation**: The gateway selects a random IP address from its pool of millions of devices.
3. **Forwarding**: The request reaches Reddit appearing to come from a residential ISP (e.g., Comcast in New York) rather than a cloud server (AWS/DigitalOcean).
4. **Response**: Reddit responds to the residential IP, which forwards the data back to MintMine.

### Types of Proxies

- **Datacenter Proxies** (AWS, Azure IPs): Fast and cheap, but easily detected and blocked by Reddit. **Not recommended.**
- **Residential Proxies** (Real User Devices): IPs assigned by ISPs to homeowners. Extremely hard to block because they look like normal user traffic. **Recommended.**
- **Mobile Proxies** (3G/4G/5G): IPs from mobile carriers. Highest trust, highest cost. **Overkill for this use case.**

## 3. Top Provider Evaluation

We evaluated providers based on **Pool Size**, **Success Rate**, **Documentation**, and **Cost Model**.

### 1. Bright Data (formerly Luminati)

_The Enterprise Standard_

- **Pros**: Largest IP pool in the world (72M+), granular targeting (City/ASN), extremely robust API, "Web Unlocker" technology that auto-retries.
- **Cons**: Most expensive, complex dashboard, strict KYC (Know Your Customer) compliance process.
- **Cost**: ~$8.40 - $15.00 / GB.
- **Verdict**: **Best for Enterprise scale**, but potentially overkill for MintMine's current stage.

### 2. Smartproxy

_The Developer's Choice (Recommended)_

- **Pros**: Excellent documentation, high-quality residential pool (40M+), easy setup, "Pay As You Go" options, reliable Reddit performance.
- **Cons**: Fewer enterprise features than Bright Data.
- **Cost**: ~$7.00 - $12.00 / GB.
- **Verdict**: **Best Balance.** High reliability without the enterprise steep learning curve or cost.

### 3. IPRoyal / Webshare

_The Budget Options_

- **Pros**: Significantly cheaper, simple setup.
- **Cons**: Smaller pools, higher failure rates (more 403s), slower speeds.
- **Cost**: ~$3.00 - $7.00 / GB.
- **Verdict**: **Good for MVP/Testing**, but may struggle with heavy pagination loads.

## 4. Scalability Logic

Using a Residential Proxy Network transforms the scalability math:

| Metric         | Without Proxies       | With Proxies (Rotating)                     |
| -------------- | --------------------- | ------------------------------------------- |
| **Identity**   | Single Server IP      | Pool of ~40M IPs                            |
| **Rate Limit** | ~50 Req / Min (Total) | ~50 Req / Min **Per Thread**                |
| **Capacity**   | ~4 users/min          | Infinite (limited only by bandwidth budget) |

**Cost Estimation**:
Fetching one Reddit JSON page is approx 20-50KB.

- 1,000 requests ≈ 50MB.
- 1GB of proxy data ≈ 20,000 requests.
- At $10/GB, **20,000 requests cost ~$10**.

## 5. Implementation Strategy

To support this in MintMine, we need to modify the `RedditMiner` class:

1. **Configuration**: Add `REDDIT_PROXY_URL` to environment variables.
2. **Adapter Logic**:
   - If proxy is configured, initialize `httpx.Client` with `proxies` argument.
   - Disable SSL verification (sometimes needed for proxy tunnels).
   - Implement specific 407 (Proxy Auth Required) error handling.
3. **Resiliency**:
   - On `403 Forbidden`: Instantly rotate session ID and retry (simulating a new user).

### Recommendation

Proceed with **Smartproxy** (or a similar mid-tier provider). It offers the stability required for a user-facing product where "loading..." spinners hanging for 30 seconds destroys trust, while keeping bandwidth costs manageable.
