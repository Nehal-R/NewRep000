"""
Wrapper to satisfy the assignment path agent/rag/retrieval.py.

It re-uses the retrieval logic you already built in agent.retrieval.
"""

from ..retrieval import retrieval_tool

__all__ = ["retrieval_tool"]
