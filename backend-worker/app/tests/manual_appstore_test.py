"""
Manual test for Apple App Store Miner
"""
from app.services.miners.apple_app_store_miner import AppleAppStoreMiner

def test():
    print("Initializing miner...")
    miner = AppleAppStoreMiner(country='us')
    
    query = "Obsidian"
    print(f"Searching for: {query}")
    results = miner.search(query, limit=5)
    
    print(f"Found {len(results)} apps")
    for app in results:
        print(f"- {app['title']} (ID: {app['appId']}) - {app['developer']}")
        
    if results:
        first_app_id = results[0]['appId']
        print(f"\nFetching reviews for first app: {first_app_id}")
        reviews = miner.get_reviews(first_app_id, count=10)
        print(f"Fetched {len(reviews)} reviews")
        for r in reviews[:3]:
            print(f"  Review: {r.title} - {r.text[:50]}...")
            
if __name__ == "__main__":
    test()
