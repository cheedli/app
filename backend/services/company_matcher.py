"""
Company Matching Service
Matches articles to companies based on company name mentions
"""

import pandas as pd
from typing import List, Dict, Optional, Set
import re
from pathlib import Path


class CompanyMatcher:
    """
    Matches articles to companies based on name mentions in text
    """

    def __init__(self, companies_csv_path: str):
        """
        Initialize with companies data

        Args:
            companies_csv_path: Path to companies.csv file
        """
        # Load all companies
        all_companies = pd.read_csv(companies_csv_path)

        # Filter for only ADWYA (68), ATB (24), and BIAT (26)
        target_company_ids = [68, 24, 26]
        self.companies_df = all_companies[all_companies['company_id'].isin(target_company_ids)]

        print(f"Loaded {len(self.companies_df)} companies (filtered for ADWYA, ATB, BIAT)")
        if len(self.companies_df) > 0:
            print(f"Companies: {self.companies_df['company_name'].tolist()}")

        self.company_names = self._build_company_index()
        # Weight title matches higher to prefer the primary company in the article
        self.field_weights = {
            'title': 4,
            'description': 2,
            'snippet': 1,
            'quote_raw': 1
        }

    def _build_company_index(self) -> Dict[int, Set[str]]:
        """
        Build an index of company names and variations for matching

        Returns:
            Dict mapping company_id to set of searchable name variations
        """
        index = {}

        for _, row in self.companies_df.iterrows():
            company_id = row['company_id']
            company_name = str(row['company_name']).strip()

            # Create variations of the company name
            variations = set()

            # Add original name
            variations.add(company_name.lower())

            # Add name without parentheses content
            name_without_parens = re.sub(r'\s*\([^)]*\)', '', company_name)
            variations.add(name_without_parens.lower().strip())

            # Add acronym if it exists in the name
            # e.g., "Amen Bank" -> might search for "Amen"
            name_parts = name_without_parens.split()
            if len(name_parts) > 1:
                # Add each significant word
                for part in name_parts:
                    if len(part) > 3:  # Only words longer than 3 chars
                        variations.add(part.lower())

            # Add abbreviated forms
            # e.g., "BIAT" from "Banque Internationale Arabe de Tunisie"
            acronym_pattern = r'\b[A-Z]{2,}\b'
            acronyms = re.findall(acronym_pattern, company_name)
            for acronym in acronyms:
                variations.add(acronym.lower())

            index[company_id] = variations

        return index

    def find_matching_companies(self, text: str) -> List[int]:
        """
        Find all companies mentioned in the given text

        Args:
            text: Article text (title, description, snippet combined)

        Returns:
            List of company_ids that are mentioned in the text
        """
        if not text or pd.isna(text):
            return []

        text_lower = text.lower()
        matched_company_ids = []

        for company_id, variations in self.company_names.items():
            # Check if any variation appears in the text
            for variation in variations:
                # Use word boundaries to avoid partial matches
                # e.g., "BNA" should not match "URBANA"
                pattern = r'\b' + re.escape(variation) + r'\b'
                if re.search(pattern, text_lower):
                    matched_company_ids.append(company_id)
                    break  # Found a match, no need to check other variations

        return matched_company_ids

    def _count_matches(self, text_lower: str, variations: Set[str]) -> int:
        """Count how many times any variation appears in a text"""
        count = 0
        for variation in variations:
            if not variation:
                continue
            pattern = r'\b' + re.escape(variation) + r'\b'
            count += len(re.findall(pattern, text_lower))
        return count

    def score_article_matches(self, article: Dict) -> Dict[int, int]:
        """
        Score article relevance for each company based on weighted field matches.
        Higher score means the article is more likely primarily about that company.
        """
        scores: Dict[int, int] = {}

        for company_id, variations in self.company_names.items():
            score = 0
            for field, weight in self.field_weights.items():
                value = article.get(field)
                if value and not pd.isna(value):
                    text_lower = str(value).lower()
                    score += self._count_matches(text_lower, variations) * weight
            if score > 0:
                scores[company_id] = score

        return scores

    def get_article_text(self, article: Dict) -> str:
        """
        Extract all text from article for matching

        Args:
            article: Article dictionary

        Returns:
            Combined text from all available fields
        """
        text_parts = []

        for field in ['title', 'description', 'snippet', 'quote_raw']:
            if field in article and article[field] and not pd.isna(article[field]):
                text_parts.append(str(article[field]))

        return " ".join(text_parts)

    def match_articles_to_companies(
        self,
        articles: List[Dict]
    ) -> Dict[int, List[Dict]]:
        """
        Match a list of articles to companies

        Args:
            articles: List of article dictionaries

        Returns:
            Dict mapping company_id to list of matching articles
        """
        company_articles = {}

        for article in articles:
            scores = self.score_article_matches(article)
            if not scores:
                continue

            # Pick the primary company by highest weighted score
            primary_company_id = max(scores, key=scores.get)

            if primary_company_id not in company_articles:
                company_articles[primary_company_id] = []

            # Add company info to article
            article_with_company = article.copy()
            article_with_company['matched_company_id'] = primary_company_id
            article_with_company['matched_company_name'] = self.get_company_name(primary_company_id)
            article_with_company['matched_company_score'] = scores[primary_company_id]

            company_articles[primary_company_id].append(article_with_company)

        return company_articles

    def get_company_name(self, company_id: int) -> str:
        """Get company name by ID"""
        row = self.companies_df[self.companies_df['company_id'] == company_id]
        if not row.empty:
            return row.iloc[0]['company_name']
        return f"Unknown Company ({company_id})"

    def get_company_info(self, company_id: int) -> Optional[Dict]:
        """Get full company information"""
        row = self.companies_df[self.companies_df['company_id'] == company_id]
        if not row.empty:
            return row.iloc[0].to_dict()
        return None

    def get_all_companies(self) -> List[Dict]:
        """Get list of all companies"""
        return self.companies_df.to_dict('records')


# Global instance
_company_matcher = None


def get_company_matcher(companies_csv_path: str = None) -> CompanyMatcher:
    """Get or create the global company matcher instance"""
    global _company_matcher

    if _company_matcher is None:
        if companies_csv_path is None:
            # Default path: project data/ directory
            companies_csv_path = Path(__file__).parent.parent.parent / "data" / "companies.csv"

        _company_matcher = CompanyMatcher(str(companies_csv_path))

    return _company_matcher
