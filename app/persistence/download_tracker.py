"""Download tracking database to avoid duplicates and track progress"""
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import List, Optional
from loguru import logger

from app.config import DATABASE_FILE


class DownloadTracker:
    """Track download status and prevent duplicates"""
    
    def __init__(self, db_path: Path = DATABASE_FILE):
        self.db_path = db_path
        self._init_database()
    
    def _init_database(self):
        """Initialize SQLite database with required tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create downloads table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS downloads (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT UNIQUE NOT NULL,
                filename TEXT,
                status TEXT NOT NULL,
                file_path TEXT,
                error_message TEXT,
                attempts INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create index on URL for fast lookups
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_url ON downloads(url)
        ''')
        
        # Create index on status
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_status ON downloads(status)
        ''')
        
        conn.commit()
        conn.close()
        logger.info(f"Database initialized at: {self.db_path}")
    
    def add_url(self, url: str, filename: Optional[str] = None):
        """Add a URL to track"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT OR IGNORE INTO downloads (url, filename, status)
                VALUES (?, ?, 'pending')
            ''', (url, filename))
            
            conn.commit()
            logger.debug(f"Added URL to tracker: {url}")
        
        except sqlite3.IntegrityError:
            logger.debug(f"URL already exists: {url}")
        
        finally:
            conn.close()
    
    def mark_in_progress(self, url: str):
        """Mark download as in progress"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE downloads
            SET status = 'in_progress',
                updated_at = ?,
                attempts = attempts + 1
            WHERE url = ?
        ''', (datetime.now(), url))
        
        conn.commit()
        conn.close()
        logger.debug(f"Marked as in progress: {url}")
    
    def mark_completed(self, url: str, file_path: Path):
        """Mark download as completed"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE downloads
            SET status = 'completed',
                file_path = ?,
                updated_at = ?
            WHERE url = ?
        ''', (str(file_path), datetime.now(), url))
        
        conn.commit()
        conn.close()
        logger.info(f"Marked as completed: {url}")
    
    def mark_failed(self, url: str, error_message: str):
        """Mark download as failed"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE downloads
            SET status = 'failed',
                error_message = ?,
                updated_at = ?
            WHERE url = ?
        ''', (error_message, datetime.now(), url))
        
        conn.commit()
        conn.close()
        logger.warning(f"Marked as failed: {url} - {error_message}")
    
    def is_completed(self, url: str) -> bool:
        """Check if URL has been successfully downloaded"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT status FROM downloads WHERE url = ?
        ''', (url,))
        
        result = cursor.fetchone()
        conn.close()
        
        return result and result[0] == 'completed'
    
    def get_pending_urls(self) -> List[dict]:
        """Get all pending URLs"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, url, filename FROM downloads
            WHERE status = 'pending'
            ORDER BY id
        ''')
        
        rows = cursor.fetchall()
        conn.close()
        
        return [
            {'id': row[0], 'url': row[1], 'filename': row[2]}
            for row in rows
        ]
    
    def get_failed_urls(self) -> List[dict]:
        """Get all failed URLs"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, url, filename, error_message, attempts FROM downloads
            WHERE status = 'failed'
            ORDER BY id
        ''')
        
        rows = cursor.fetchall()
        conn.close()
        
        return [
            {
                'id': row[0],
                'url': row[1],
                'filename': row[2],
                'error_message': row[3],
                'attempts': row[4]
            }
            for row in rows
        ]
    
    def get_statistics(self) -> dict:
        """Get download statistics"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT status, COUNT(*) FROM downloads
            GROUP BY status
        ''')
        
        stats = dict(cursor.fetchall())
        
        cursor.execute('SELECT COUNT(*) FROM downloads')
        total = cursor.fetchone()[0]
        
        conn.close()
        
        return {
            'total': total,
            'completed': stats.get('completed', 0),
            'pending': stats.get('pending', 0),
            'in_progress': stats.get('in_progress', 0),
            'failed': stats.get('failed', 0)
        }
    
    def reset_failed_urls(self):
        """Reset failed URLs to pending for retry"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE downloads
            SET status = 'pending',
                error_message = NULL,
                updated_at = ?
            WHERE status = 'failed'
        ''')
        
        rows_updated = cursor.rowcount
        conn.commit()
        conn.close()
        
        logger.info(f"Reset {rows_updated} failed URLs to pending")
        return rows_updated
    
    def clear_all(self):
        """Clear all download records"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM downloads')
        
        conn.commit()
        conn.close()
        
        logger.warning("Cleared all download records")
    
    def generate_report(self) -> str:
        """Generate a summary report"""
        stats = self.get_statistics()
        failed_urls = self.get_failed_urls()
        
        report = f"""
=== Download Report ===
Total URLs: {stats['total']}
✓ Completed: {stats['completed']}
⏳ Pending: {stats['pending']}
⚡ In Progress: {stats['in_progress']}
✗ Failed: {stats['failed']}

Success Rate: {(stats['completed'] / stats['total'] * 100) if stats['total'] > 0 else 0:.1f}%
"""
        
        if failed_urls:
            report += "\n=== Failed Downloads ===\n"
            for item in failed_urls:
                report += f"\n{item['id']}. {item['filename'] or item['url']}"
                report += f"\n   Error: {item['error_message']}"
                report += f"\n   Attempts: {item['attempts']}\n"
        
        return report
