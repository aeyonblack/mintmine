"""
Search Streaming Events

Defines event types and utilities for real-time search progress streaming.
"""
from enum import Enum
from typing import Optional, Any, Callable, Awaitable
from pydantic import BaseModel


class SearchEventType(str, Enum):
    """Types of events emitted during search execution."""
    STATUS = "status"           # General status update
    SOURCE_START = "source_start"     # Source search started
    SOURCE_COMPLETE = "source_complete"  # Source search finished
    PROCESSING = "processing"    # Post-fetch processing phase
    RESULT = "result"           # Final result payload
    ERROR = "error"             # Error occurred


class SearchEvent(BaseModel):
    """
    A real-time event emitted during search execution.
    
    Serialized as JSON and sent over SSE stream.
    """
    type: SearchEventType
    source: Optional[str] = None  # Source ID (for source-specific events)
    message: Optional[str] = None  # Human-readable status
    data: Optional[Any] = None    # Payload (e.g., final results)
    count: Optional[int] = None   # Result count (for source_complete)

    def to_sse(self) -> str:
        """Format as Server-Sent Event line."""
        return f"data: {self.model_dump_json()}\n\n"


# Type alias for progress callback
ProgressCallback = Callable[[SearchEvent], Awaitable[None]]


def create_event(
    event_type: SearchEventType,
    source: Optional[str] = None,
    message: Optional[str] = None,
    data: Optional[Any] = None,
    count: Optional[int] = None,
) -> SearchEvent:
    """Factory function for creating search events."""
    return SearchEvent(
        type=event_type,
        source=source,
        message=message,
        data=data,
        count=count,
    )
