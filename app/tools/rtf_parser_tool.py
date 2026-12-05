"""RTF parser tool to extract hyperlinks"""
import re
from pathlib import Path
from typing import List, Set
from striprtf.striprtf import rtf_to_text
from loguru import logger


class RtfParserTool:
    """Extract hyperlinks from RTF documents"""
    
    @staticmethod
    def extract_links(rtf_file_path: Path) -> List[str]:
        """
        Extract all Google Drive links from RTF file
        
        Args:
            rtf_file_path: Path to RTF file
        
        Returns:
            List of unique URLs found in the document
        """
        logger.info(f"Parsing RTF file: {rtf_file_path}")
        
        try:
            # Read RTF content
            with open(rtf_file_path, 'r', encoding='utf-8', errors='ignore') as f:
                rtf_content = f.read()
            
            # Extract links using multiple methods
            links = set()
            
            # Method 1: Extract from RTF hyperlink fields
            hyperlink_links = RtfParserTool._extract_from_hyperlink_fields(rtf_content)
            links.update(hyperlink_links)
            
            # Method 2: Extract from plain text (after converting RTF to text)
            text_links = RtfParserTool._extract_from_plain_text(rtf_content)
            links.update(text_links)
            
            # Method 3: Direct URL pattern matching in raw RTF
            raw_links = RtfParserTool._extract_from_raw_rtf(rtf_content)
            links.update(raw_links)
            
            # Filter only Google Drive links
            drive_links = [link for link in links if 'drive.google.com' in link]
            
            logger.success(f"Found {len(drive_links)} Google Drive links in RTF file")
            
            return list(drive_links)
        
        except Exception as e:
            logger.error(f"Failed to parse RTF file: {e}")
            raise
    
    @staticmethod
    def _extract_from_hyperlink_fields(rtf_content: str) -> Set[str]:
        """
        Extract URLs from RTF hyperlink field instructions
        
        RTF hyperlinks are stored as:
        {\\field{\\*\\fldinst HYPERLINK "URL"}{\\fldrslt Link Text}}
        """
        links = set()
        
        # Pattern to match HYPERLINK field instructions
        pattern = r'\\fldinst\s+HYPERLINK\s+"([^"]+)"'
        matches = re.findall(pattern, rtf_content)
        
        links.update(matches)
        logger.debug(f"Extracted {len(matches)} links from hyperlink fields")
        
        return links
    
    @staticmethod
    def _extract_from_plain_text(rtf_content: str) -> Set[str]:
        """Extract URLs after converting RTF to plain text"""
        links = set()
        
        try:
            # Convert RTF to plain text
            plain_text = rtf_to_text(rtf_content)
            
            # Pattern to match URLs
            url_pattern = r'https?://[^\s<>"{}|\\^`\[\]]+'
            matches = re.findall(url_pattern, plain_text)
            
            # Clean up URLs (remove trailing punctuation)
            cleaned_links = [
                re.sub(r'[,;.!?)\]]+$', '', url) for url in matches
            ]
            
            links.update(cleaned_links)
            logger.debug(f"Extracted {len(cleaned_links)} links from plain text")
        
        except Exception as e:
            logger.warning(f"Failed to convert RTF to text: {e}")
        
        return links
    
    @staticmethod
    def _extract_from_raw_rtf(rtf_content: str) -> Set[str]:
        """Extract URLs directly from raw RTF content"""
        links = set()
        
        # Pattern for complete Google Drive URLs
        drive_pattern = r'https://drive\.google\.com/file/d/[a-zA-Z0-9_-]+/(?:view|edit)[^\s\\"]*'
        matches = re.findall(drive_pattern, rtf_content)
        
        # Clean up any RTF artifacts
        cleaned_links = []
        for url in matches:
            # Remove RTF control characters
            url = re.sub(r'\\[a-z]+\d*\s*', '', url)
            url = re.sub(r'[{}]', '', url)
            url = url.strip()
            
            # Remove query parameters that might be artifacts
            # Keep only valid query parameters like ?usp=drive_link
            if url:
                cleaned_links.append(url)
        
        links.update(cleaned_links)
        logger.debug(f"Extracted {len(cleaned_links)} links from raw RTF")
        
        return links
    
    @staticmethod
    def clean_url(url: str) -> str:
        """Clean and normalize URL"""
        # Remove whitespace
        url = url.strip()
        
        # Decode HTML entities if present
        url = url.replace('%20', ' ').replace('%2F', '/')
        
        # Ensure proper format
        if not url.startswith('http'):
            url = 'https://' + url
        
        return url
    
    @staticmethod
    def extract_link_with_context(rtf_file_path: Path) -> List[dict]:
        """
        Extract links with their surrounding context (like numbered list)
        
        Returns:
            List of dicts with 'url' and 'context' keys
        """
        logger.info(f"Extracting links with context from: {rtf_file_path}")
        
        try:
            with open(rtf_file_path, 'r', encoding='utf-8', errors='ignore') as f:
                rtf_content = f.read()
            
            # Convert to plain text
            plain_text = rtf_to_text(rtf_content)
            
            links_with_context = []
            
            # Pattern to match numbered items with URLs
            # Example: "1. RestTemplate: https://drive.google.com/file/d/.../view?usp=drive_link"
            pattern = r'(\d+)\.\s+([^:]+):\s+(https://drive\.google\.com/[^\s]+)'
            
            matches = re.findall(pattern, plain_text)
            
            for number, name, url in matches:
                links_with_context.append({
                    'number': int(number),
                    'name': name.strip(),
                    'url': url.strip(),
                    'filename': f"{number}. {name.strip()}.pdf"
                })
            
            logger.success(f"Extracted {len(links_with_context)} links with context")
            
            return links_with_context
        
        except Exception as e:
            logger.error(f"Failed to extract links with context: {e}")
            raise
