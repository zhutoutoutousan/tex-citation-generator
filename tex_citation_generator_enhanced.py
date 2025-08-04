#!/usr/bin/env python3
"""
Enhanced TeX Citation Generator

This enhanced script processes .tex files to:
1. Find all .tex files in the current directory
2. Extract paragraphs from each file
3. Search multiple academic databases for relevant papers
4. Generate BibTeX citations with better formatting
5. Add citations to the .tex files
"""

import os
import re
import requests
import json
import time
import argparse
from pathlib import Path
from typing import List, Dict, Tuple, Optional
import logging
from dataclasses import dataclass
from urllib.parse import quote_plus
import hashlib
import xml.etree.ElementTree as ET
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('citation_generator.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

@dataclass
class AcademicPaper:
    """Represents an academic paper with metadata"""
    title: str
    authors: List[str]
    year: Optional[int]
    journal: Optional[str]
    doi: Optional[str]
    url: Optional[str]
    abstract: Optional[str]
    bibtex_key: str
    relevance_score: float = 0.0
    source: str = "unknown"

class EnhancedAcademicDatabaseSearcher:
    """Enhanced searcher with better parsing and more databases"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        
    def search_arxiv(self, query: str, max_results: int = 5) -> List[AcademicPaper]:
        """Search arXiv for relevant papers with proper XML parsing"""
        try:
            url = "http://export.arxiv.org/api/query"
            params = {
                'search_query': f'all:"{query}"',
                'start': 0,
                'max_results': max_results,
                'sortBy': 'relevance',
                'sortOrder': 'descending'
            }
            
            response = self.session.get(url, params=params, timeout=15)
            response.raise_for_status()
            
            papers = []
            try:
                root = ET.fromstring(response.content)
                
                # Find all entry elements
                for entry in root.findall('.//{http://www.w3.org/2005/Atom}entry'):
                    title_elem = entry.find('.//{http://www.w3.org/2005/Atom}title')
                    title = title_elem.text.strip() if title_elem is not None else ""
                    
                    # Extract authors
                    authors = []
                    for author in entry.findall('.//{http://www.w3.org/2005/Atom}author/{http://www.w3.org/2005/Atom}name'):
                        if author.text:
                            authors.append(author.text.strip())
                    
                    # Extract summary (abstract)
                    summary_elem = entry.find('.//{http://www.w3.org/2005/Atom}summary')
                    abstract = summary_elem.text.strip() if summary_elem is not None else ""
                    
                    # Extract ID (URL)
                    id_elem = entry.find('.//{http://www.w3.org/2005/Atom}id')
                    url = id_elem.text if id_elem is not None else ""
                    
                    # Extract published date for year
                    published_elem = entry.find('.//{http://www.w3.org/2005/Atom}published')
                    year = None
                    if published_elem is not None and published_elem.text:
                        try:
                            year = int(published_elem.text[:4])
                        except ValueError:
                            pass
                    
                    if title:
                        bibtex_key = self._generate_bibtex_key(title, authors[0] if authors else "Unknown")
                        
                        paper = AcademicPaper(
                            title=title,
                            authors=authors,
                            year=year,
                            journal="arXiv",
                            doi=None,
                            url=url,
                            abstract=abstract,
                            bibtex_key=bibtex_key,
                            source="arxiv"
                        )
                        papers.append(paper)
                        
            except ET.ParseError as e:
                logger.warning(f"XML parsing error for arXiv: {e}")
                # Fallback to regex parsing
                papers = self._fallback_arxiv_parsing(response.text)
            
            return papers
            
        except Exception as e:
            logger.error(f"Error searching arXiv: {e}")
            return []
    
    def _fallback_arxiv_parsing(self, response_text: str) -> List[AcademicPaper]:
        """Fallback parsing method for arXiv using regex"""
        papers = []
        entries = re.findall(r'<entry>(.*?)</entry>', response_text, re.DOTALL)
        
        for entry in entries:
            title_match = re.search(r'<title>(.*?)</title>', entry)
            authors = re.findall(r'<name>(.*?)</name>', entry)
            summary_match = re.search(r'<summary>(.*?)</summary>', entry)
            id_match = re.search(r'<id>(.*?)</id>', entry)
            
            if title_match:
                title = title_match.group(1).strip()
                bibtex_key = self._generate_bibtex_key(title, authors[0] if authors else "Unknown")
                
                paper = AcademicPaper(
                    title=title,
                    authors=authors,
                    year=None,
                    journal="arXiv",
                    doi=None,
                    url=id_match.group(1) if id_match else None,
                    abstract=summary_match.group(1).strip() if summary_match else None,
                    bibtex_key=bibtex_key,
                    source="arxiv"
                )
                papers.append(paper)
        
        return papers
    
    def search_semantic_scholar(self, query: str, max_results: int = 5) -> List[AcademicPaper]:
        """Search Semantic Scholar for relevant papers"""
        try:
            url = "https://api.semanticscholar.org/graph/v1/paper/search"
            params = {
                'query': query,
                'limit': max_results,
                'fields': 'title,authors,year,venue,abstract,url,doi'
            }
            
            response = self.session.get(url, params=params, timeout=15)
            response.raise_for_status()
            
            data = response.json()
            papers = []
            
            for item in data.get('data', []):
                authors = [author.get('name', '') for author in item.get('authors', [])]
                title = item.get('title', '')
                
                if title:
                    bibtex_key = self._generate_bibtex_key(title, authors[0] if authors else "Unknown")
                    
                    paper = AcademicPaper(
                        title=title,
                        authors=authors,
                        year=item.get('year'),
                        journal=item.get('venue'),
                        doi=item.get('doi'),
                        url=item.get('url'),
                        abstract=item.get('abstract'),
                        bibtex_key=bibtex_key,
                        source="semantic_scholar"
                    )
                    papers.append(paper)
            
            return papers
            
        except Exception as e:
            logger.error(f"Error searching Semantic Scholar: {e}")
            return []
    
    def search_crossref(self, query: str, max_results: int = 5) -> List[AcademicPaper]:
        """Search Crossref for academic papers"""
        try:
            url = "https://api.crossref.org/works"
            params = {
                'query': query,
                'rows': max_results,
                'select': 'DOI,title,author,published-print,container-title,abstract'
            }
            
            response = self.session.get(url, params=params, timeout=15)
            response.raise_for_status()
            
            data = response.json()
            papers = []
            
            for item in data.get('message', {}).get('items', []):
                title = item.get('title', [''])[0] if item.get('title') else ''
                authors = [author.get('given', '') + ' ' + author.get('family', '') 
                          for author in item.get('author', [])]
                year = item.get('published-print', {}).get('date-parts', [[]])[0][0] if item.get('published-print') else None
                journal = item.get('container-title', [''])[0] if item.get('container-title') else None
                doi = item.get('DOI')
                abstract = item.get('abstract')
                
                if title:
                    bibtex_key = self._generate_bibtex_key(title, authors[0] if authors else "Unknown")
                    
                    paper = AcademicPaper(
                        title=title,
                        authors=authors,
                        year=year,
                        journal=journal,
                        doi=doi,
                        url=f"https://doi.org/{doi}" if doi else None,
                        abstract=abstract,
                        bibtex_key=bibtex_key,
                        source="crossref"
                    )
                    papers.append(paper)
            
            return papers
            
        except Exception as e:
            logger.error(f"Error searching Crossref: {e}")
            return []
    
    def _generate_bibtex_key(self, title: str, first_author: str) -> str:
        """Generate a unique BibTeX key from title and author"""
        # Clean the title and author
        clean_title = re.sub(r'[^\w\s]', '', title.lower())
        clean_author = re.sub(r'[^\w\s]', '', first_author.lower())
        
        # Take first few words of title and author's last name
        title_words = clean_title.split()[:3]
        author_last = clean_author.split()[-1] if clean_author.split() else "unknown"
        
        key = f"{author_last}_{'_'.join(title_words)}"
        
        # Ensure uniqueness by adding hash if needed
        if len(key) > 50:
            key = key[:47] + "..."
        
        # Add timestamp for uniqueness
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        key = f"{key}_{timestamp}"
        
        return key
    
    def search_all_databases(self, query: str, max_results_per_db: int = 3) -> List[AcademicPaper]:
        """Search all available academic databases"""
        all_papers = []
        
        # Search arXiv
        logger.info(f"Searching arXiv for: {query}")
        arxiv_papers = self.search_arxiv(query, max_results_per_db)
        all_papers.extend(arxiv_papers)
        
        # Search Semantic Scholar
        logger.info(f"Searching Semantic Scholar for: {query}")
        semantic_papers = self.search_semantic_scholar(query, max_results_per_db)
        all_papers.extend(semantic_papers)
        
        # Search Crossref
        logger.info(f"Searching Crossref for: {query}")
        crossref_papers = self.search_crossref(query, max_results_per_db)
        all_papers.extend(crossref_papers)
        
        # Remove duplicates and sort by relevance
        unique_papers = self._remove_duplicates(all_papers)
        unique_papers.sort(key=lambda x: x.relevance_score, reverse=True)
        
        return unique_papers
    
    def _remove_duplicates(self, papers: List[AcademicPaper]) -> List[AcademicPaper]:
        """Remove duplicate papers based on title similarity"""
        unique_papers = []
        seen_titles = set()
        
        for paper in papers:
            # Normalize title for comparison
            normalized_title = re.sub(r'[^\w\s]', '', paper.title.lower())
            
            if normalized_title not in seen_titles:
                seen_titles.add(normalized_title)
                unique_papers.append(paper)
        
        return unique_papers

class EnhancedTeXProcessor:
    """Enhanced TeX processor with better paragraph extraction and citation handling"""
    
    def __init__(self):
        self.searcher = EnhancedAcademicDatabaseSearcher()
        self.bibtex_entries = {}
    
    def find_tex_files(self, directory: str = ".") -> List[Path]:
        """Find all .tex files in the directory"""
        tex_files = []
        for file_path in Path(directory).rglob("*.tex"):
            tex_files.append(file_path)
        return tex_files
    
    def extract_paragraphs(self, tex_file: Path) -> List[str]:
        """Extract paragraphs from a TeX file with enhanced parsing"""
        try:
            with open(tex_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Remove comments
            content = re.sub(r'%.*$', '', content, flags=re.MULTILINE)
            
            # Extract content between \begin{document} and \end{document}
            doc_match = re.search(r'\\begin\{document\}(.*?)\\end\{document\}', content, re.DOTALL)
            if not doc_match:
                return []
            
            doc_content = doc_match.group(1)
            
            # Split into paragraphs (more sophisticated splitting)
            paragraphs = re.split(r'\n\s*\n|\s*\\par\s*|\\section\{[^}]*\}|\subsection\{[^}]*\}', doc_content)
            
            # Clean and filter paragraphs
            clean_paragraphs = []
            for para in paragraphs:
                para = para.strip()
                # Remove LaTeX commands but keep text
                para = re.sub(r'\\[a-zA-Z]+\{[^}]*\}', '', para)
                para = re.sub(r'\\[a-zA-Z]+', '', para)
                para = re.sub(r'\\[a-zA-Z]+\{[^}]*\}', '', para)  # Remove nested commands
                
                # Only keep paragraphs with substantial content
                if len(para) > 50 and not para.startswith('\\') and not para.startswith('\\'):
                    clean_paragraphs.append(para)
            
            return clean_paragraphs
            
        except Exception as e:
            logger.error(f"Error extracting paragraphs from {tex_file}: {e}")
            return []
    
    def generate_bibtex_entry(self, paper: AcademicPaper) -> str:
        """Generate a properly formatted BibTeX entry for a paper"""
        entry = f"@article{{{paper.bibtex_key},\n"
        
        if paper.authors:
            # Format authors properly
            formatted_authors = []
            for author in paper.authors:
                if author.strip():
                    formatted_authors.append(author.strip())
            if formatted_authors:
                entry += f"  author = {{{' and '.join(formatted_authors)}}},\n"
        
        entry += f"  title = {{{paper.title}}},\n"
        
        if paper.year:
            entry += f"  year = {{{paper.year}}},\n"
        
        if paper.journal:
            entry += f"  journal = {{{paper.journal}}},\n"
        
        if paper.doi:
            entry += f"  doi = {{{paper.doi}}},\n"
        
        if paper.url:
            entry += f"  url = {{{paper.url}}},\n"
        
        if paper.abstract:
            # Clean and truncate abstract
            abstract = paper.abstract.replace('\n', ' ').replace('  ', ' ')
            abstract = abstract[:300] + "..." if len(abstract) > 300 else abstract
            entry += f"  abstract = {{{abstract}}},\n"
        
        # Add source information
        entry += f"  note = {{Source: {paper.source}}},\n"
        
        entry += "}\n"
        return entry
    
    def add_citations_to_tex(self, tex_file: Path, paragraph_papers: Dict[str, List[AcademicPaper]]) -> None:
        """Add citations to the TeX file with better formatting"""
        try:
            with open(tex_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Create bibliography file
            bib_file = tex_file.with_suffix('.bib')
            bib_entries = []
            
            # Add citations to paragraphs
            for paragraph, papers in paragraph_papers.items():
                if papers:
                    # Find the paragraph in the content and add citations
                    for paper in papers:
                        citation = f"\\cite{{{paper.bibtex_key}}}"
                        
                        # Add citation at the end of the paragraph
                        if paragraph in content:
                            # Find the paragraph and add citation
                            para_pattern = re.escape(paragraph)
                            replacement = f"{paragraph} {citation}"
                            content = re.sub(para_pattern, replacement, content, count=1)
                        
                        # Add to bibliography entries
                        bib_entries.append(self.generate_bibtex_entry(paper))
            
            # Write updated content
            with open(tex_file, 'w', encoding='utf-8') as f:
                f.write(content)
            
            # Write bibliography file
            if bib_entries:
                with open(bib_file, 'w', encoding='utf-8') as f:
                    f.write('\n'.join(bib_entries))
                
                logger.info(f"Created bibliography file: {bib_file}")
            
            logger.info(f"Updated {tex_file} with citations")
            
        except Exception as e:
            logger.error(f"Error adding citations to {tex_file}: {e}")
    
    def process_tex_file(self, tex_file: Path, max_papers_per_paragraph: int = 2) -> None:
        """Process a single TeX file with enhanced features"""
        logger.info(f"Processing {tex_file}")
        
        # Extract paragraphs
        paragraphs = self.extract_paragraphs(tex_file)
        logger.info(f"Found {len(paragraphs)} paragraphs")
        
        # Search for relevant papers for each paragraph
        paragraph_papers = {}
        
        for i, paragraph in enumerate(paragraphs):
            logger.info(f"Processing paragraph {i+1}/{len(paragraphs)}")
            
            # Create search query from paragraph
            # Take first few sentences and key terms
            sentences = re.split(r'[.!?]+', paragraph)
            search_query = ' '.join(sentences[:2])  # First two sentences
            
            # Search for papers
            papers = self.searcher.search_all_databases(search_query, max_papers_per_paragraph)
            
            if papers:
                paragraph_papers[paragraph] = papers
                logger.info(f"Found {len(papers)} relevant papers for paragraph {i+1}")
                
                # Log found papers
                for j, paper in enumerate(papers):
                    logger.info(f"  Paper {j+1}: {paper.title} ({paper.source})")
            
            # Add delay to be respectful to APIs
            time.sleep(2)
        
        # Add citations to the file
        if paragraph_papers:
            self.add_citations_to_tex(tex_file, paragraph_papers)
        else:
            logger.info(f"No relevant papers found for {tex_file}")
    
    def process_all_tex_files(self, directory: str = ".", max_papers_per_paragraph: int = 2) -> None:
        """Process all TeX files in the directory"""
        tex_files = self.find_tex_files(directory)
        
        if not tex_files:
            logger.warning("No .tex files found in the directory")
            return
        
        logger.info(f"Found {len(tex_files)} .tex files")
        
        for tex_file in tex_files:
            try:
                self.process_tex_file(tex_file, max_papers_per_paragraph)
            except Exception as e:
                logger.error(f"Error processing {tex_file}: {e}")
                continue

def main():
    """Main function"""
    parser = argparse.ArgumentParser(description="Enhanced TeX Citation Generator")
    parser.add_argument(
        "--directory", "-d", 
        default=".", 
        help="Directory to search for .tex files (default: current directory)"
    )
    parser.add_argument(
        "--max-papers", "-m", 
        type=int, 
        default=2, 
        help="Maximum papers per paragraph (default: 2)"
    )
    parser.add_argument(
        "--verbose", "-v", 
        action="store_true", 
        help="Enable verbose logging"
    )
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    processor = EnhancedTeXProcessor()
    processor.process_all_tex_files(args.directory, args.max_papers)
    
    logger.info("Enhanced citation generation completed!")

if __name__ == "__main__":
    main() 