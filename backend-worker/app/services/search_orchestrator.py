"""
Search Orchestrator

Coordinates parallel searches across multiple sources.
Single responsibility: execute searches and aggregate results.
Supports both synchronous (request/response) and streaming modes.
"""
import asyncio
from typing import AsyncIterator

from app.models.search import (
    UnifiedSearchRequest,
    UnifiedSearchResponse,
)
from app.services.search.streaming import (
    SearchEvent,
    SearchEventType,
    create_event,
)


class SearchOrchestrator:
    """
    Orchestrates parallel search using intention-aware pipelines.
    
    Delegates execution to specific strategies:
    - KeywordPipeline: Precision-focused (keyword mode)
    - HybridPipeline: Discovery-focused (conversation/hybrid mode)
    """
    
    def __init__(self):
        # Initialize pipelines
        from app.services.search.pipelines import KeywordPipeline, HybridPipeline
        
        self.pipelines = {
            "keyword": KeywordPipeline(),
            "conversation": HybridPipeline(),
            "hybrid": HybridPipeline(),
            "review_mining": KeywordPipeline(),
        }
    
    async def search(self, request: UnifiedSearchRequest) -> UnifiedSearchResponse:
        """
        Execute search using the appropriate pipeline for the request mode.
        Standard request/response pattern (no streaming).
        """
        mode = request.mode if request.mode in self.pipelines else "keyword"
        pipeline = self.pipelines[mode]
        
        try:
            return await pipeline.execute(request)
        except Exception as e:
            return UnifiedSearchResponse(
                success=False,
                query=request.query,
                total_results=0,
                results=[],
                sources_queried=request.sources,
                source_breakdown=[],
                timing_ms=0,
                message=f"Search failed: {str(e)}"
            )
    
    async def stream_search(
        self, 
        request: UnifiedSearchRequest
    ) -> AsyncIterator[SearchEvent]:
        """
        Execute search with real-time event streaming.
        
        Yields SearchEvent objects as the search progresses.
        The final event contains the complete response.
        """
        mode = request.mode if request.mode in self.pipelines else "keyword"
        pipeline = self.pipelines[mode]
        
        # Queue for collecting events from the callback
        event_queue: asyncio.Queue[SearchEvent] = asyncio.Queue()
        
        # Progress callback that puts events in the queue
        async def on_progress(event: SearchEvent):
            await event_queue.put(event)
        
        # Run the pipeline in a task
        async def run_pipeline():
            try:
                response = await pipeline.execute(request, on_progress=on_progress)
                # Signal completion with results
                await event_queue.put(create_event(
                    SearchEventType.RESULT,
                    message="Search complete",
                    data=response.model_dump()
                ))
            except Exception as e:
                await event_queue.put(create_event(
                    SearchEventType.ERROR,
                    message=f"Search failed: {str(e)}"
                ))
            finally:
                # Sentinel to stop iteration
                await event_queue.put(None)  # type: ignore
        
        # Start the pipeline task
        task = asyncio.create_task(run_pipeline())
        
        # Yield status event at start
        yield create_event(
            SearchEventType.STATUS,
            message="Initializing search..."
        )
        
        # Yield events from the queue until we get the sentinel
        while True:
            event = await event_queue.get()
            if event is None:
                break
            yield event
        
        # Ensure task is complete
        await task
