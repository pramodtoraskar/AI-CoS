"""Memory store using ChromaDB for vector storage and DuckDB for structured data."""
import json
from datetime import datetime
from typing import List, Dict, Any, Optional
import chromadb
from chromadb.config import Settings as ChromaSettings
import duckdb
from pathlib import Path
import sys

# Add parent directory to path for config import
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config import settings


class MemoryStore:
    """Unified memory store combining ChromaDB (vector) and DuckDB (structured)."""
    
    def __init__(self):
        """Initialize memory stores."""
        # Initialize ChromaDB for vector storage
        self.chroma_client = chromadb.PersistentClient(
            path=settings.chroma_db_path,
            settings=ChromaSettings(anonymized_telemetry=False)
        )
        self.vector_collection = self.chroma_client.get_or_create_collection(
            name="ai_cos_memory",
            metadata={"hnsw:space": "cosine"}
        )
        
        # Initialize DuckDB for structured data
        self.db_path = settings.memory_db_path
        self.conn = duckdb.connect(self.db_path)
        self._init_schema()
    
    def _init_schema(self):
        """Initialize database schema."""
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id VARCHAR PRIMARY KEY,
                title VARCHAR,
                description TEXT,
                priority VARCHAR,
                status VARCHAR,
                due_date TIMESTAMP,
                created_at TIMESTAMP,
                updated_at TIMESTAMP,
                agent_type VARCHAR,
                metadata TEXT
            )
        """)
        
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS notes (
                id VARCHAR PRIMARY KEY,
                content TEXT,
                source VARCHAR,
                created_at TIMESTAMP,
                agent_type VARCHAR,
                metadata TEXT
            )
        """)
        
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS reflections (
                id VARCHAR PRIMARY KEY,
                date DATE,
                content TEXT,
                type VARCHAR,  -- 'daily' or 'weekly'
                created_at TIMESTAMP,
                metadata TEXT
            )
        """)
        
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS learning_items (
                id VARCHAR PRIMARY KEY,
                title VARCHAR,
                description TEXT,
                type VARCHAR,  -- 'course', 'paper', 'article', etc.
                status VARCHAR,
                progress INTEGER,
                created_at TIMESTAMP,
                updated_at TIMESTAMP,
                metadata TEXT
            )
        """)
        
        self.conn.commit()
    
    def store_task(self, task_id: str, title: str, description: str, 
                   priority: str, status: str = "pending",
                   due_date: Optional[datetime] = None,
                   agent_type: str = "planner",
                   metadata: Optional[Dict] = None):
        """Store a task in structured DB and vector DB."""
        now = datetime.now()
        metadata_str = json.dumps(metadata or {})
        
        # Store in DuckDB
        self.conn.execute("""
            INSERT OR REPLACE INTO tasks 
            (id, title, description, priority, status, due_date, created_at, updated_at, agent_type, metadata)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (task_id, title, description, priority, status, due_date, now, now, agent_type, metadata_str))
        
        # Store in ChromaDB for semantic search
        self.vector_collection.add(
            ids=[f"task_{task_id}"],
            documents=[f"{title}\n{description}"],
            metadatas=[{
                "type": "task",
                "task_id": task_id,
                "priority": priority,
                "status": status,
                "agent_type": agent_type
            }]
        )
        
        self.conn.commit()
    
    def store_note(self, note_id: str, content: str, source: str,
                   agent_type: str = "meeting",
                   metadata: Optional[Dict] = None):
        """Store a note in both databases."""
        now = datetime.now()
        metadata_str = json.dumps(metadata or {})
        
        # Store in DuckDB
        self.conn.execute("""
            INSERT OR REPLACE INTO notes 
            (id, content, source, created_at, agent_type, metadata)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (note_id, content, source, now, agent_type, metadata_str))
        
        # Store in ChromaDB
        self.vector_collection.add(
            ids=[f"note_{note_id}"],
            documents=[content],
            metadatas=[{
                "type": "note",
                "note_id": note_id,
                "source": source,
                "agent_type": agent_type
            }]
        )
        
        self.conn.commit()
    
    def store_reflection(self, reflection_id: str, date: datetime, content: str,
                        reflection_type: str = "daily",
                        metadata: Optional[Dict] = None):
        """Store a reflection."""
        now = datetime.now()
        metadata_str = json.dumps(metadata or {})
        
        self.conn.execute("""
            INSERT OR REPLACE INTO reflections 
            (id, date, content, type, created_at, metadata)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (reflection_id, date.date(), content, reflection_type, now, metadata_str))
        
        self.vector_collection.add(
            ids=[f"reflection_{reflection_id}"],
            documents=[content],
            metadatas=[{
                "type": "reflection",
                "reflection_id": reflection_id,
                "reflection_type": reflection_type,
                "date": str(date.date())
            }]
        )
        
        self.conn.commit()
    
    def store_learning_item(self, item_id: str, title: str, description: str,
                           item_type: str, status: str = "in_progress",
                           progress: int = 0,
                           metadata: Optional[Dict] = None):
        """Store a learning item."""
        now = datetime.now()
        metadata_str = json.dumps(metadata or {})
        
        self.conn.execute("""
            INSERT OR REPLACE INTO learning_items 
            (id, title, description, type, status, progress, created_at, updated_at, metadata)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (item_id, title, description, item_type, status, progress, now, now, metadata_str))
        
        self.vector_collection.add(
            ids=[f"learning_{item_id}"],
            documents=[f"{title}\n{description}"],
            metadatas=[{
                "type": "learning",
                "item_id": item_id,
                "item_type": item_type,
                "status": status,
                "progress": progress
            }]
        )
        
        self.conn.commit()
    
    def search_memory(self, query: str, n_results: int = 5,
                     filter_metadata: Optional[Dict] = None) -> List[Dict]:
        """Semantic search across all stored memories."""
        results = self.vector_collection.query(
            query_texts=[query],
            n_results=n_results,
            where=filter_metadata
        )
        
        return [
            {
                "id": results["ids"][0][i],
                "document": results["documents"][0][i],
                "metadata": results["metadatas"][0][i],
                "distance": results["distances"][0][i] if "distances" in results else None
            }
            for i in range(len(results["ids"][0]))
        ]
    
    def get_tasks(self, status: Optional[str] = None,
                  agent_type: Optional[str] = None,
                  limit: int = 100) -> List[Dict]:
        """Get tasks from structured DB."""
        query = "SELECT * FROM tasks WHERE 1=1"
        params = []
        
        if status:
            query += " AND status = ?"
            params.append(status)
        if agent_type:
            query += " AND agent_type = ?"
            params.append(agent_type)
        
        query += " ORDER BY created_at DESC LIMIT ?"
        params.append(limit)
        
        result = self.conn.execute(query, params).fetchall()
        columns = ["id", "title", "description", "priority", "status", 
                  "due_date", "created_at", "updated_at", "agent_type", "metadata"]
        
        return [dict(zip(columns, row)) for row in result]
    
    def get_recent_reflections(self, reflection_type: str = "daily",
                              limit: int = 7) -> List[Dict]:
        """Get recent reflections."""
        result = self.conn.execute("""
            SELECT * FROM reflections 
            WHERE type = ? 
            ORDER BY date DESC 
            LIMIT ?
        """, (reflection_type, limit)).fetchall()
        
        columns = ["id", "date", "content", "type", "created_at", "metadata"]
        return [dict(zip(columns, row)) for row in result]
    
    def close(self):
        """Close database connections."""
        self.conn.close()

