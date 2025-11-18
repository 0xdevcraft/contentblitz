# utils/seo_analyzer.py
import re
from typing import Dict, List, Any
from collections import Counter
import math

class SEOAnalyzer:
    """
    Analyzes content for SEO optimization and provides recommendations
    """
    
    def __init__(self):
        self.ideal_keyword_density = (1.0, 3.0)  # 1-3% range
        self.min_word_count = 300
        self.ideal_word_count = (1000, 2000)
        self.max_heading_gap = 300  # words between headings
        
    def analyze(self, content: str, target_keywords: List[str]) -> Dict[str, Any]:
        """Comprehensive SEO analysis"""
        
        # Basic metrics
        word_count = self._count_words(content)
        character_count = len(content)
        
        # Keyword analysis
        keyword_metrics = self._analyze_keywords(content, target_keywords)
        
        # Readability
        readability = self._calculate_readability(content)
        
        # Structure analysis
        structure = self._analyze_structure(content)
        
        # Calculate overall score
        overall_score = self._calculate_seo_score(
            word_count,
            keyword_metrics,
            readability,
            structure
        )
        
        # Generate recommendations
        recommendations = self._generate_recommendations(
            word_count,
            keyword_metrics,
            readability,
            structure
        )
        
        return {
            "overall_score": overall_score,
            "word_count": word_count,
            "character_count": character_count,
            "keyword_metrics": keyword_metrics,
            "readability": readability,
            "structure": structure,
            "recommendations": recommendations,
            "seo_grade": self._get_grade(overall_score)
        }
    
    def _count_words(self, text: str) -> int:
        """Count words in text"""
        return len(re.findall(r'\b\w+\b', text))
    
    def _analyze_keywords(self, content: str, keywords: List[str]) -> Dict[str, Any]:
        """Analyze keyword usage"""
        
        content_lower = content.lower()
        word_count = self._count_words(content)
        
        keyword_data = {}
        
        for keyword in keywords:
            keyword_lower = keyword.lower()
            count = content_lower.count(keyword_lower)
            density = (count / word_count * 100) if word_count > 0 else 0
            
            # Check keyword placement
            in_first_paragraph = keyword_lower in content_lower[:500]
            in_headings = self._keyword_in_headings(content, keyword_lower)
            
            keyword_data[keyword] = {
                "count": count,
                "density": round(density, 2),
                "in_first_paragraph": in_first_paragraph,
                "in_headings": in_headings,
                "optimal": self.ideal_keyword_density[0] <= density <= self.ideal_keyword_density[1]
            }
        
        return keyword_data
    
    def _keyword_in_headings(self, content: str, keyword: str) -> bool:
        """Check if keyword appears in headings"""
        heading_pattern = r'^#+\s+(.+)$'
        headings = re.findall(heading_pattern, content, re.MULTILINE)
        
        for heading in headings:
            if keyword in heading.lower():
                return True
        return False
    
    def _calculate_readability(self, text: str) -> Dict[str, Any]:
        """Calculate readability metrics"""
        
        # Flesch Reading Ease approximation
        words = re.findall(r'\b\w+\b', text)
        sentences = re.split(r'[.!?]+', text)
        syllables = sum(self._count_syllables(word) for word in words)
        
        word_count = len(words)
        sentence_count = len([s for s in sentences if s.strip()])
        
        if word_count == 0 or sentence_count == 0:
            return {"score": 0, "grade": "N/A"}
        
        avg_sentence_length = word_count / sentence_count
        avg_syllables_per_word = syllables / word_count
        
        # Flesch Reading Ease formula
        flesch_score = 206.835 - 1.015 * avg_sentence_length - 84.6 * avg_syllables_per_word
        flesch_score = max(0, min(100, flesch_score))
        
        return {
            "flesch_reading_ease": round(flesch_score, 1),
            "avg_sentence_length": round(avg_sentence_length, 1),
            "avg_syllables_per_word": round(avg_syllables_per_word, 2),
            "grade_level": self._flesch_to_grade(flesch_score),
            "readability_verdict": self._get_readability_verdict(flesch_score)
        }
    
    def _count_syllables(self, word: str) -> int:
        """Estimate syllable count (simplified)"""
        word = word.lower()
        count = 0
        vowels = "aeiouy"
        previous_was_vowel = False
        
        for char in word:
            is_vowel = char in vowels
            if is_vowel and not previous_was_vowel:
                count += 1
            previous_was_vowel = is_vowel
        
        # Adjust for silent 'e'
        if word.endswith('e'):
            count -= 1
        
        return max(1, count)
    
    def _flesch_to_grade(self, score: float) -> str:
        """Convert Flesch score to grade level"""
        if score >= 90:
            return "5th grade"
        elif score >= 80:
            return "6th grade"
        elif score >= 70:
            return "7th grade"
        elif score >= 60:
            return "8-9th grade"
        elif score >= 50:
            return "10-12th grade"
        elif score >= 30:
            return "College"
        else:
            return "College graduate"
    
    def _get_readability_verdict(self, score: float) -> str:
        """Get readability verdict"""
        if score >= 80:
            return "Very easy to read"
        elif score >= 70:
            return "Easy to read"
        elif score >= 60:
            return "Plain English"
        elif score >= 50:
            return "Fairly difficult"
        elif score >= 30:
            return "Difficult"
        else:
            return "Very difficult"
    
    def _analyze_structure(self, content: str) -> Dict[str, Any]:
        """Analyze content structure"""
        
        # Find headings
        heading_pattern = r'^(#+)\s+(.+)$'
        headings = re.findall(heading_pattern, content, re.MULTILINE)
        
        # Count heading levels
        h1_count = sum(1 for h in headings if len(h[0]) == 1)
        h2_count = sum(1 for h in headings if len(h[0]) == 2)
        h3_count = sum(1 for h in headings if len(h[0]) == 3)
        
        # Check for lists
        bullet_lists = len(re.findall(r'^\s*[-*+]\s+', content, re.MULTILINE))
        numbered_lists = len(re.findall(r'^\s*\d+\.\s+', content, re.MULTILINE))
        
        # Check for links
        links = len(re.findall(r'\[.+?\]\(.+?\)', content))
        
        # Check for images
        images = len(re.findall(r'!\[.*?\]\(.+?\)', content))
        
        return {
            "total_headings": len(headings),
            "h1_count": h1_count,
            "h2_count": h2_count,
            "h3_count": h3_count,
            "has_bullet_lists": bullet_lists > 0,
            "has_numbered_lists": numbered_lists > 0,
            "link_count": links,
            "image_count": images,
            "proper_hierarchy": self._check_heading_hierarchy(headings)
        }
    
    def _check_heading_hierarchy(self, headings: List[tuple]) -> bool:
        """Check if heading hierarchy is proper"""
        if not headings:
            return True
        
        levels = [len(h[0]) for h in headings]
        
        # Should start with H1
        if levels[0] != 1:
            return False
        
        # Check for proper progression
        for i in range(1, len(levels)):
            if levels[i] - levels[i-1] > 1:
                return False
        
        return True
    
    def _calculate_seo_score(self, word_count: int, keyword_metrics: Dict, 
                            readability: Dict, structure: Dict) -> int:
        """Calculate overall SEO score (0-100)"""
        
        score = 0
        
        # Word count (20 points)
        if word_count >= self.ideal_word_count[0]:
            score += 20
        elif word_count >= self.min_word_count:
            score += 10
        
        # Keyword optimization (30 points)
        if keyword_metrics:
            optimal_keywords = sum(1 for k in keyword_metrics.values() if k["optimal"])
            keyword_score = (optimal_keywords / len(keyword_metrics)) * 30
            score += keyword_score
        
        # Readability (20 points)
        flesch_score = readability.get("flesch_reading_ease", 0)
        if flesch_score >= 60:
            score += 20
        elif flesch_score >= 50:
            score += 15
        elif flesch_score >= 30:
            score += 10
        
        # Structure (30 points)
        structure_score = 0
        if structure["total_headings"] >= 3:
            structure_score += 10
        if structure["proper_hierarchy"]:
            structure_score += 10
        if structure["has_bullet_lists"] or structure["has_numbered_lists"]:
            structure_score += 5
        if structure["link_count"] > 0:
            structure_score += 5
        
        score += structure_score
        
        return min(100, int(score))
    
    def _generate_recommendations(self, word_count: int, keyword_metrics: Dict,
                                 readability: Dict, structure: Dict) -> List[str]:
        """Generate actionable SEO recommendations"""
        
        recommendations = []
        
        # Word count recommendations
        if word_count < self.min_word_count:
            recommendations.append(f"⚠️ Content is too short. Add at least {self.min_word_count - word_count} more words.")
        elif word_count < self.ideal_word_count[0]:
            recommendations.append(f"💡 Consider expanding to {self.ideal_word_count[0]}+ words for better SEO.")
        
        # Keyword recommendations
        for keyword, metrics in keyword_metrics.items():
            if metrics["count"] == 0:
                recommendations.append(f"⚠️ Target keyword '{keyword}' not found in content.")
            elif not metrics["optimal"]:
                if metrics["density"] < self.ideal_keyword_density[0]:
                    recommendations.append(f"💡 Increase usage of '{keyword}' (current: {metrics['density']}%).")
                else:
                    recommendations.append(f"⚠️ Reduce usage of '{keyword}' to avoid keyword stuffing (current: {metrics['density']}%).")
            
            if not metrics["in_first_paragraph"]:
                recommendations.append(f"💡 Include '{keyword}' in the first paragraph.")
            
            if not metrics["in_headings"]:
                recommendations.append(f"💡 Use '{keyword}' in at least one heading.")
        
        # Readability recommendations
        flesch_score = readability.get("flesch_reading_ease", 0)
        if flesch_score < 60:
            recommendations.append("💡 Simplify language for better readability. Use shorter sentences and simpler words.")
        
        if readability.get("avg_sentence_length", 0) > 25:
            recommendations.append("💡 Break up long sentences for better readability.")
        
        # Structure recommendations
        if structure["h1_count"] == 0:
            recommendations.append("⚠️ Add an H1 heading (main title).")
        elif structure["h1_count"] > 1:
            recommendations.append("⚠️ Use only one H1 heading per page.")
        
        if structure["total_headings"] < 3:
            recommendations.append("💡 Add more subheadings (H2, H3) to improve structure.")
        
        if not structure["proper_hierarchy"]:
            recommendations.append("⚠️ Fix heading hierarchy (H1 → H2 → H3).")
        
        if not structure["has_bullet_lists"] and not structure["has_numbered_lists"]:
            recommendations.append("💡 Add bullet points or numbered lists to improve scannability.")
        
        if structure["link_count"] == 0:
            recommendations.append("💡 Add relevant internal and external links.")
        
        if structure["image_count"] == 0:
            recommendations.append("💡 Add images to make content more engaging.")
        
        return recommendations if recommendations else ["✅ Content is well-optimized for SEO!"]
    
    def _get_grade(self, score: int) -> str:
        """Convert score to letter grade"""
        if score >= 90:
            return "A"
        elif score >= 80:
            return "B"
        elif score >= 70:
            return "C"
        elif score >= 60:
            return "D"
        else:
            return "F"
