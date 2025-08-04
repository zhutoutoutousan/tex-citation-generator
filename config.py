"""
Configuration file for the TeX Citation Generator

This file contains configuration settings and API keys for the academic database searches.
"""

import os
from typing import Dict, List

# Academic Database Configuration
DATABASE_CONFIG = {
    "arxiv": {
        "enabled": True,
        "max_results": 5,
        "timeout": 15,
        "delay_between_requests": 1.0
    },
    "semantic_scholar": {
        "enabled": True,
        "max_results": 5,
        "timeout": 15,
        "delay_between_requests": 1.0,
        "api_key": os.getenv("SEMANTIC_SCHOLAR_API_KEY", None)
    },
    "crossref": {
        "enabled": True,
        "max_results": 5,
        "timeout": 15,
        "delay_between_requests": 1.0
    },
    "google_scholar": {
        "enabled": False,  # Requires special API access
        "max_results": 5,
        "timeout": 15,
        "delay_between_requests": 2.0
    }
}

# TeX Processing Configuration
TEX_CONFIG = {
    "min_paragraph_length": 50,
    "max_papers_per_paragraph": 2,
    "citation_style": "\\cite{key}",
    "bibtex_entry_type": "article",
    "include_abstract": True,
    "abstract_max_length": 300
}

# Search Configuration
SEARCH_CONFIG = {
    "query_max_length": 200,
    "use_sentences_for_query": 2,
    "min_relevance_score": 0.0,
    "remove_duplicates": True,
    "sort_by_relevance": True
}

# Logging Configuration
LOGGING_CONFIG = {
    "level": "INFO",
    "file": "citation_generator.log",
    "format": "%(asctime)s - %(levelname)s - %(message)s",
    "max_file_size": 10 * 1024 * 1024,  # 10MB
    "backup_count": 5
}

# Output Configuration
OUTPUT_CONFIG = {
    "create_backup": True,
    "backup_suffix": ".backup",
    "overwrite_existing_bib": False,
    "bib_file_suffix": ".bib",
    "include_source_info": True
}

# Rate Limiting Configuration
RATE_LIMIT_CONFIG = {
    "requests_per_minute": 60,
    "delay_between_paragraphs": 2.0,
    "delay_between_files": 5.0,
    "max_concurrent_requests": 1
}

# Academic Paper Filtering
PAPER_FILTER_CONFIG = {
    "min_year": 2010,
    "max_year": None,  # None means current year
    "preferred_journals": [
        "Nature", "Science", "Cell", "PNAS",
        "IEEE Transactions", "ACM", "arXiv"
    ],
    "exclude_keywords": [
        "preprint", "draft", "unpublished"
    ],
    "include_keywords": []
}

# BibTeX Key Generation
BIBTEX_KEY_CONFIG = {
    "max_length": 50,
    "include_timestamp": True,
    "timestamp_format": "%Y%m%d_%H%M%S",
    "separator": "_",
    "clean_special_chars": True
}

# Error Handling Configuration
ERROR_CONFIG = {
    "continue_on_error": True,
    "max_retries": 3,
    "retry_delay": 5.0,
    "log_errors": True,
    "save_error_log": True
}

def get_config() -> Dict:
    """Get the complete configuration dictionary"""
    return {
        "databases": DATABASE_CONFIG,
        "tex": TEX_CONFIG,
        "search": SEARCH_CONFIG,
        "logging": LOGGING_CONFIG,
        "output": OUTPUT_CONFIG,
        "rate_limit": RATE_LIMIT_CONFIG,
        "paper_filter": PAPER_FILTER_CONFIG,
        "bibtex_key": BIBTEX_KEY_CONFIG,
        "error": ERROR_CONFIG
    }

def validate_config(config: Dict) -> bool:
    """Validate the configuration settings"""
    try:
        # Check required fields
        required_sections = ["databases", "tex", "search", "logging"]
        for section in required_sections:
            if section not in config:
                print(f"Error: Missing required configuration section: {section}")
                return False
        
        # Validate database configuration
        for db_name, db_config in config["databases"].items():
            if not isinstance(db_config, dict):
                print(f"Error: Invalid database configuration for {db_name}")
                return False
            
            required_db_fields = ["enabled", "max_results", "timeout"]
            for field in required_db_fields:
                if field not in db_config:
                    print(f"Error: Missing required field '{field}' in {db_name} configuration")
                    return False
        
        # Validate numeric fields
        numeric_fields = [
            ("tex", "min_paragraph_length"),
            ("tex", "max_papers_per_paragraph"),
            ("search", "query_max_length"),
            ("rate_limit", "requests_per_minute")
        ]
        
        for section, field in numeric_fields:
            if section in config and field in config[section]:
                value = config[section][field]
                if not isinstance(value, (int, float)) or value < 0:
                    print(f"Error: Invalid numeric value for {section}.{field}: {value}")
                    return False
        
        return True
        
    except Exception as e:
        print(f"Error validating configuration: {e}")
        return False

def get_api_keys() -> Dict[str, str]:
    """Get API keys from environment variables"""
    return {
        "semantic_scholar": os.getenv("SEMANTIC_SCHOLAR_API_KEY"),
        "crossref": os.getenv("CROSSREF_API_KEY"),
        "google_scholar": os.getenv("GOOGLE_SCHOLAR_API_KEY")
    }

def setup_environment():
    """Setup environment variables for API keys"""
    # You can set these environment variables or modify this function
    # to load them from a .env file or other source
    
    # Example of setting up environment variables
    # os.environ["SEMANTIC_SCHOLAR_API_KEY"] = "your_api_key_here"
    # os.environ["CROSSREF_API_KEY"] = "your_api_key_here"
    
    pass

if __name__ == "__main__":
    # Test configuration
    config = get_config()
    if validate_config(config):
        print("Configuration is valid!")
    else:
        print("Configuration has errors!")
    
    # Show API keys status
    api_keys = get_api_keys()
    print("\nAPI Keys Status:")
    for service, key in api_keys.items():
        status = "✓ Set" if key else "✗ Not set"
        print(f"  {service}: {status}") 