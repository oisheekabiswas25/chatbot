"""Enhanced Q&A handler using keyword matching and text analysis"""
import re
from typing import List, Tuple, Dict
from collections import Counter


class SimpleQAHandler:
    """Enhanced keyword-based Q&A system with smart query detection"""
    
    def __init__(self):
        self.stop_words = {
            'a', 'an', 'and', 'are', 'as', 'at', 'be', 'by', 'for', 'from',
            'has', 'he', 'in', 'is', 'it', 'its', 'of', 'on', 'that', 'the',
            'to', 'was', 'will', 'with', 'can', 'could', 'should', 'would', 
            'may', 'might', 'do', 'does', 'did', 'this', 'these', 'those',
            'i', 'you', 'me', 'my', 'your', 'have', 'had', 'been', 'being'
        }
        
        # Special query patterns
        self.summary_keywords = {'summarize', 'summary', 'overview', 'brief', 'gist', 'main', 'key'}
        self.list_keywords = {'list', 'enumerate', 'show', 'give', 'tell', 'name'}
        self.explain_keywords = {'explain', 'describe', 'elaborate', 'detail', 'clarify', 'define', 'meaning'}
        self.analyze_keywords = {'analyze', 'analysis', 'structure', 'organization', 'sections', 'parts'}
        self.suggest_keywords = {'suggest', 'improve', 'add', 'missing', 'recommendations', 'better', 'enhance', 'ideas'}
        self.what_keywords = {'what', "what's", 'whats', 'contains', 'includes', 'about', 'content'}
        self.how_keywords = {'how', 'many', 'much', 'long', 'count'}
    
    def detect_query_type(self, query: str) -> str:
        """Detect the type of query being asked"""
        query_lower = query.lower()
        query_words = set(query_lower.split())
        
        if query_words & self.summary_keywords:
            return 'summary'
        elif query_words & self.analyze_keywords:
            return 'analyze'
        elif query_words & self.suggest_keywords:
            return 'suggest'
        elif query_words & self.list_keywords:
            return 'list'
        elif query_words & self.explain_keywords:
            return 'explain'
        elif query_words & self.what_keywords:
            return 'what'
        elif query_words & self.how_keywords:
            return 'how'
        else:
            return 'specific'
    
    def extract_keywords(self, text: str) -> List[str]:
        """Extract keywords from text by removing stop words"""
        # Convert to lowercase and split into words
        words = re.findall(r'\b[a-zA-Z]+\b', text.lower())
        # Remove stop words
        keywords = [word for word in words if word not in self.stop_words and len(word) > 2]
        return keywords
    
    def generate_summary(self, document_text: str) -> str:
        """Generate a summary of the document"""
        if not document_text:
            return "❌ No document content available."
        
        # Split into sentences
        sentences = re.split(r'[.!?]+', document_text)
        sentences = [s.strip() for s in sentences if len(s.strip()) > 30]
        
        if not sentences:
            return "❌ Could not extract meaningful sentences from document."
        
        # Extract key information
        all_words = self.extract_keywords(document_text)
        word_freq = Counter(all_words)
        
        # Score sentences based on keyword frequency
        sentence_scores = []
        for sentence in sentences:
            sentence_keywords = set(self.extract_keywords(sentence))
            score = sum(word_freq[word] for word in sentence_keywords)
            if score > 0:
                sentence_scores.append((sentence, score))
        
        # Sort by score and get top sentences
        sentence_scores.sort(key=lambda x: x[1], reverse=True)
        
        # Get top 5 sentences for summary
        top_sentences = [sent for sent, score in sentence_scores[:5]]
        
        # Build summary response
        response = "📄 **DOCUMENT SUMMARY**\n\n"
        
        # Add document stats
        word_count = len(document_text.split())
        char_count = len(document_text)
        response += f"📊 **Stats**: {word_count:,} words | {char_count:,} characters\n\n"
        
        # Add top keywords
        top_keywords = [word for word, count in word_freq.most_common(10)]
        response += f"🔑 **Key Topics**: {', '.join(top_keywords)}\n\n"
        
        # Add key sentences
        response += "📝 **Key Points**:\n\n"
        for i, sentence in enumerate(top_sentences, 1):
            response += f"{i}. {sentence}\n\n"
        
        return response.strip()
    
    def extract_lists_and_points(self, document_text: str) -> str:
        """Extract bullet points, numbered lists, or key items from document"""
        # Look for bullet points or numbered items
        bullet_pattern = r'(?:^|\n)[\s]*[•\-\*◦▪▫→➤]\s*(.+?)(?=\n|$)'
        number_pattern = r'(?:^|\n)[\s]*\d+[\.\)]\s*(.+?)(?=\n|$)'
        
        bullets = re.findall(bullet_pattern, document_text, re.MULTILINE)
        numbers = re.findall(number_pattern, document_text, re.MULTILINE)
        
        response = "📋 **DOCUMENT LISTS & POINTS**\n\n"
        
        if bullets:
            response += "🔹 **Bullet Points Found**:\n"
            for item in bullets[:10]:  # Limit to 10 items
                response += f"  • {item.strip()}\n"
            response += "\n"
        
        if numbers:
            response += "🔢 **Numbered Items Found**:\n"
            for i, item in enumerate(numbers[:10], 1):
                response += f"  {i}. {item.strip()}\n"
            response += "\n"
        
        if not bullets and not numbers:
            # Extract sentences that start with keywords suggesting items
            item_keywords = ['first', 'second', 'third', 'additionally', 'furthermore', 'moreover', 'also']
            sentences = re.split(r'[.!?]+', document_text)
            items = []
            for sentence in sentences:
                sentence_lower = sentence.strip().lower()
                if any(sentence_lower.startswith(kw) for kw in item_keywords):
                    items.append(sentence.strip())
            
            if items:
                response += "📌 **Key Items**:\n"
                for i, item in enumerate(items[:10], 1):
                    response += f"  {i}. {item}\n"
                response += "\n"
            else:
                response += "ℹ️ No explicit lists found. Try asking for a summary instead.\n"
        
        return response.strip()
    
    def analyze_document(self, document_text: str) -> str:
        """Analyze document structure and content"""
        if not document_text:
            return "❌ No document to analyze."
        
        response = "🔍 **DOCUMENT ANALYSIS**\n\n"
        
        # Basic stats
        words = document_text.split()
        word_count = len(words)
        char_count = len(document_text)
        sentences = re.split(r'[.!?]+', document_text)
        sentence_count = len([s for s in sentences if s.strip()])
        
        response += f"📊 **Statistics**:\n"
        response += f"  • Words: {word_count:,}\n"
        response += f"  • Characters: {char_count:,}\n"
        response += f"  • Sentences: {sentence_count:,}\n"
        response += f"  • Avg words/sentence: {word_count//sentence_count if sentence_count > 0 else 0}\n\n"
        
        # Detect structure elements
        has_headings = bool(re.search(r'(?:^|\n)[A-Z][A-Z\s]{5,}(?:\n|$)', document_text))
        has_bullets = bool(re.search(r'[•\-\*]', document_text))
        has_numbers = bool(re.search(r'(?:^|\n)\d+[\.\)]', document_text, re.MULTILINE))
        has_emails = bool(re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', document_text))
        has_phones = bool(re.search(r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b', document_text))
        has_urls = bool(re.search(r'https?://|www\.', document_text))
        has_dates = bool(re.search(r'\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b|\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{1,2},?\s+\d{4}\b', document_text))
        
        response += f"📋 **Content Types Found**:\n"
        if has_headings:
            response += f"  ✅ Headings/Titles\n"
        if has_bullets:
            response += f"  ✅ Bullet points\n"
        if has_numbers:
            response += f"  ✅ Numbered lists\n"
        if has_emails:
            response += f"  ✅ Email addresses\n"
        if has_phones:
            response += f"  ✅ Phone numbers\n"
        if has_urls:
            response += f"  ✅ URLs/Links\n"
        if has_dates:
            response += f"  ✅ Dates\n"
        
        if not any([has_headings, has_bullets, has_numbers, has_emails, has_phones, has_urls, has_dates]):
            response += f"  • Plain text only\n"
        response += "\n"
        
        # Content analysis
        all_keywords = self.extract_keywords(document_text)
        word_freq = Counter(all_keywords)
        top_keywords = [word for word, count in word_freq.most_common(15)]
        
        response += f"🔑 **Main Topics**:\n"
        response += f"  {', '.join(top_keywords[:10])}\n\n"
        
        # Identify document type
        doc_type = self._guess_document_type(document_text, word_freq)
        response += f"📄 **Document Type**: {doc_type}\n\n"
        
        # Sections/paragraphs
        paragraphs = [p.strip() for p in document_text.split('\n\n') if len(p.strip()) > 30]
        response += f"📑 **Structure**: {len(paragraphs)} sections/paragraphs\n"
        
        return response.strip()
    
    def suggest_improvements(self, document_text: str) -> str:
        """Suggest what could be added or improved in the document"""
        if not document_text:
            return "❌ No document to analyze."
        
        response = "💡 **SUGGESTIONS FOR IMPROVEMENT**\n\n"
        
        suggestions = []
        
        # Check for missing elements
        has_summary = any(word in document_text.lower() for word in ['summary', 'overview', 'abstract'])
        has_conclusion = any(word in document_text.lower() for word in ['conclusion', 'summary', 'closing'])
        has_contact = bool(re.search(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}', document_text))
        has_dates = bool(re.search(r'\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)', document_text))
        has_numbers = bool(re.search(r'\d+[\.\)]', document_text, re.MULTILINE))
        has_bullets = bool(re.search(r'[•\-\*]', document_text))
        
        # Analyze document type and give specific suggestions
        all_keywords = self.extract_keywords(document_text)
        word_freq = Counter(all_keywords)
        top_words = set([word for word, count in word_freq.most_common(20)])
        
        # Resume-specific suggestions
        if any(word in top_words for word in ['experience', 'education', 'skills', 'work', 'project']):
            response += "📄 **Document Type**: Resume/CV\n\n"
            response += "✨ **Recommended Additions**:\n"
            
            if 'skills' not in document_text.lower():
                suggestions.append("• Add a **Skills** section (technical, soft skills)")
            if 'project' not in document_text.lower():
                suggestions.append("• Include **Projects** with descriptions")
            if not has_contact:
                suggestions.append("• Add **contact info** (email, phone, LinkedIn)")
            if 'certification' not in document_text.lower():
                suggestions.append("• Add **Certifications** if you have any")
            if 'achievement' not in document_text.lower():
                suggestions.append("• Highlight **achievements** with metrics (e.g., 'increased by 30%')")
            if not has_bullets:
                suggestions.append("• Use **bullet points** for better readability")
            
            suggestions.append("• Add **measurable results** for each role (numbers, percentages)")
            suggestions.append("• Include **keywords** relevant to your target job")
            suggestions.append("• Add **portfolio/GitHub** links if applicable")
        
        # Report/Document suggestions
        elif any(word in top_words for word in ['analysis', 'data', 'results', 'research', 'findings']):
            response += "📄 **Document Type**: Report/Analysis\n\n"
            response += "✨ **Recommended Additions**:\n"
            
            if not has_summary:
                suggestions.append("• Add an **Executive Summary** at the beginning")
            if not has_conclusion:
                suggestions.append("• Include a **Conclusion** section")
            if 'methodology' not in document_text.lower():
                suggestions.append("• Describe your **methodology**")
            if not has_numbers or not has_bullets:
                suggestions.append("• Add **charts/tables** or visualizations (describe data)")
            suggestions.append("• Include **recommendations** based on findings")
            suggestions.append("• Add **references** or sources")
        
        # Business document suggestions
        elif any(word in top_words for word in ['company', 'business', 'client', 'project', 'proposal']):
            response += "📄 **Document Type**: Business Document\n\n"
            response += "✨ **Recommended Additions**:\n"
            
            if not has_summary:
                suggestions.append("• Add an **Executive Summary**")
            if not has_dates:
                suggestions.append("• Include **timeline/deadlines**")
            if not has_contact:
                suggestions.append("• Add **contact information**")
            suggestions.append("• Include **budget/cost** estimates")
            suggestions.append("• Add **next steps** or action items")
            suggestions.append("• Include **stakeholder** roles and responsibilities")
        
        # General document
        else:
            response += "📄 **Document Type**: General Document\n\n"
            response += "✨ **Recommended Additions**:\n"
            
            if not has_summary:
                suggestions.append("• Add an **introduction/overview**")
            if not has_conclusion:
                suggestions.append("• Add a **summary/conclusion**")
            if not has_bullets and not has_numbers:
                suggestions.append("• Use **bullet points** or **numbered lists** for clarity")
            suggestions.append("• Add **headings** for different sections")
            suggestions.append("• Include **examples** to illustrate points")
            suggestions.append("• Add **visual elements** (tables, diagrams)")
        
        # Add general quality improvements
        response += "\n"
        for suggestion in suggestions[:8]:  # Limit to 8 suggestions
            response += f"{suggestion}\n"
        
        response += "\n💪 **Quality Improvements**:\n"
        response += "• Make sentences clearer and more concise\n"
        response += "• Check spelling and grammar\n"
        response += "• Use active voice instead of passive\n"
        response += "• Add specific numbers and metrics\n"
        response += "• Break long paragraphs into shorter ones\n"
        
        return response.strip()
    
    def analyze_what_in_document(self, document_text: str) -> str:
        """Tell user what's actually in the document"""
        if not document_text:
            return "❌ No document uploaded yet."
        
        response = "📋 **WHAT'S IN YOUR DOCUMENT**\n\n"
        
        # Extract specific information
        emails = re.findall(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', document_text)
        phones = re.findall(r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b', document_text)
        urls = re.findall(r'https?://[^\s]+|www\.[^\s]+', document_text)
        dates = re.findall(r'\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b|\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{1,2},?\s+\d{4}\b', document_text)
        
        # Find potential headings (all caps or Title Case lines)
        headings = re.findall(r'(?:^|\n)([A-Z][A-Z\s]{5,})(?:\n|$)|(?:^|\n)([A-Z][a-z]+(?:\s+[A-Z][a-z]+){1,4})(?:\n|$)', document_text)
        headings = [h[0] or h[1] for h in headings if h[0] or h[1]]
        
        # Get key topics
        all_keywords = self.extract_keywords(document_text)
        word_freq = Counter(all_keywords)
        top_topics = [word for word, count in word_freq.most_common(10)]
        
        response += "📊 **Quick Facts**:\n"
        response += f"  • {len(document_text.split())} words\n"
        response += f"  • {len(document_text.split('.'))} sentences (approx)\n"
        response += f"  • Main topics: {', '.join(top_topics[:5])}\n\n"
        
        if headings:
            response += "📑 **Sections/Headings** (found {}):\n".format(len(headings[:10]))
            for heading in headings[:10]:
                response += f"  • {heading.strip()}\n"
            response += "\n"
        
        if emails:
            response += "📧 **Email(s) Found**:\n"
            for email in set(emails):
                response += f"  • {email}\n"
            response += "\n"
        
        if phones:
            response += "📞 **Phone Number(s) Found**:\n"
            for phone in set(phones):
                response += f"  • {phone}\n"
            response += "\n"
        
        if urls:
            response += "🔗 **Link(s) Found**:\n"
            for url in list(set(urls))[:5]:
                response += f"  • {url}\n"
            response += "\n"
        
        if dates:
            response += "📅 **Date(s) Mentioned**:\n"
            for date in list(set(dates))[:5]:
                response += f"  • {date}\n"
            response += "\n"
        
        # Find lists
        bullets = re.findall(r'(?:^|\n)[\s]*[•\-\*]\s*(.+?)(?=\n|$)', document_text, re.MULTILINE)
        if bullets:
            response += f"📝 **Lists Found**: {len(bullets)} bullet points\n\n"
        
        response += "💡 **Try asking**:\n"
        response += "  • 'summarize' - Get overview\n"
        response += "  • 'analyze' - Deep dive into structure\n"
        response += "  • 'suggest improvements' - Get recommendations\n"
        response += f"  • Questions about: {', '.join(top_topics[:3])}\n"
        
        return response.strip()
    
    def _guess_document_type(self, text: str, word_freq: Counter) -> str:
        """Guess the type of document based on content"""
        top_words = set([word for word, count in word_freq.most_common(20)])
        text_lower = text.lower()
        
        if any(word in top_words for word in ['experience', 'education', 'skills', 'university', 'degree']):
            return "Resume/CV"
        elif any(word in text_lower for word in ['dear hiring', 'position', 'application']):
            return "Cover Letter"
        elif any(word in top_words for word in ['analysis', 'research', 'study', 'findings', 'methodology']):
            return "Research/Report"
        elif any(word in top_words for word in ['proposal', 'project', 'budget', 'timeline']):
            return "Business Proposal"
        elif any(word in top_words for word in ['invoice', 'payment', 'amount', 'total']):
            return "Invoice/Financial"
        elif any(word in top_words for word in ['agreement', 'terms', 'conditions', 'party']):
            return "Contract/Agreement"
        else:
            return "General Document"
    
    def find_relevant_sentences(self, query: str, document_text: str, top_n: int = 5) -> List[str]:
        """Find most relevant sentences from document based on query keywords"""
        if not document_text or not query:
            return []
        
        # Extract query keywords
        query_keywords = set(self.extract_keywords(query))
        
        if not query_keywords:
            return []
        
        # Split document into sentences
        sentences = re.split(r'[.!?]+', document_text)
        sentence_scores = []
        
        for sentence in sentences:
            if len(sentence.strip()) < 20:  # Skip very short sentences
                continue
            
            # Extract sentence keywords
            sentence_keywords = set(self.extract_keywords(sentence))
            
            # Calculate relevance score
            matches = query_keywords.intersection(sentence_keywords)
            score = len(matches) * 2  # Base score for matches
            
            # Boost score for multiple keyword matches
            if len(matches) > 1:
                score += len(matches) * 3
            
            # Boost if keywords appear close together in sentence
            sentence_lower = sentence.lower()
            for keyword in matches:
                if keyword in sentence_lower:
                    score += 1
            
            if score > 0:
                sentence_scores.append((sentence.strip(), score))
        
        # Sort by score and return top sentences
        sentence_scores.sort(key=lambda x: x[1], reverse=True)
        return [sent for sent, score in sentence_scores[:top_n]]
    
    def generate_response(self, query: str, document_text: str) -> str:
        """Generate an enhanced response based on document content"""
        if not query or len(query.strip()) < 2:
            return "❌ Please provide a valid question."
        
        query_lower = query.lower().strip()
        
        # Handle conversational inputs
        if query_lower in ['hi', 'hello', 'hey', 'yo', 'sup', 'greetings']:
            if document_text:
                return "👋 Hey! I've got your document loaded. What would you like to know? Try 'summarize', 'what's in this document', or ask anything specific!"
            else:
                return "👋 Hello! Upload a document first, then I can help you understand it better! I can summarize, analyze, suggest improvements, and answer specific questions."
        
        if query_lower in ['help', 'what can you do', 'commands', 'options']:
            help_text = "🤖 **Here's what I can do**:\n\n"
            help_text += "📊 **Overview Commands**:\n"
            help_text += "  • 'summarize' - Get document overview\n"
            help_text += "  • 'analyze' - Deep structure analysis\n"
            help_text += "  • 'what's in this document' - See contents\n\n"
            help_text += "💡 **Improvement Commands**:\n"
            help_text += "  • 'suggest improvements' - Get recommendations\n"
            help_text += "  • 'what can I add' - Find missing elements\n\n"
            help_text += "📝 **Info Commands**:\n"
            help_text += "  • 'list main points' - Extract lists\n"
            help_text += "  • 'how many words' - Get statistics\n\n"
            help_text += "🔍 **Or just ask naturally!**\n"
            help_text += "  Examples: 'What are the skills?', 'Tell me about experience', 'Explain the projects'"
            return help_text
        
        if query_lower in ['thanks', 'thank you', 'thx', 'cool', 'awesome', 'great']:
            return "😊 You're welcome! Anything else you'd like to know about the document?"
        
        if not document_text:
            return "❌ No document uploaded yet! Please upload a PDF, DOCX, TXT, or Excel file first, then I can help you with: summaries, analysis, suggestions, and answering questions!"
        
        # Detect query type
        query_type = self.detect_query_type(query)
        
        # Handle different query types
        if query_type == 'summary':
            return self.generate_summary(document_text)
        
        elif query_type == 'analyze':
            return self.analyze_document(document_text)
        
        elif query_type == 'suggest':
            return self.suggest_improvements(document_text)
        
        elif query_type == 'what':
            return self.analyze_what_in_document(document_text)
        
        elif query_type == 'list':
            return self.extract_lists_and_points(document_text)
        
        elif query_type == 'how':
            # For "how many" type questions, provide stats
            all_keywords = self.extract_keywords(document_text)
            word_freq = Counter(all_keywords)
            words = document_text.split()
            sentences = [s.strip() for s in re.split(r'[.!?]+', document_text) if s.strip()]
            
            response = "📊 **DOCUMENT STATISTICS**\n\n"
            response += f"• **Words**: {len(words):,}\n"
            response += f"• **Characters**: {len(document_text):,}\n"
            response += f"• **Sentences**: {len(sentences):,}\n"
            response += f"• **Paragraphs**: {len(document_text.split(chr(10) + chr(10))):,}\n"
            response += f"• **Unique words**: {len(set(all_keywords)):,}\n\n"
            
            response += f"🔑 **Most frequent topics**:\n"
            for word, count in word_freq.most_common(10):
                response += f"  • {word}: {count} times\n"
            
            return response
        
        # For specific questions, find relevant sentences
        relevant_sentences = self.find_relevant_sentences(query, document_text, top_n=5)
        
        if not relevant_sentences:
            return self._generate_fallback_response(query, document_text)
        
        # Format response based on query type
        if query_type == 'explain':
            response = "💡 **EXPLANATION**\n\n"
        else:
            response = "📄 **ANSWER**\n\n"
        
        for i, sentence in enumerate(relevant_sentences, 1):
            response += f"{i}. {sentence}\n\n"
        
        return response.strip()
    
    def _generate_fallback_response(self, query: str, document_text: str) -> str:
        """Generate enhanced fallback response when no specific match found"""
        # Extract query keywords
        query_keywords = self.extract_keywords(query)
        
        if not query_keywords:
            # If no keywords, provide document overview
            return self.generate_summary(document_text)
        
        # Check if keywords appear in document at all
        doc_lower = document_text.lower()
        found_keywords = [kw for kw in query_keywords if kw in doc_lower]
        
        if not found_keywords:
            # Provide helpful suggestions
            all_keywords = self.extract_keywords(document_text)
            word_freq = Counter(all_keywords)
            top_topics = [word for word, count in word_freq.most_common(10)]
            
            response = f"🔍 **NOT FOUND**: {', '.join(query_keywords)}\n\n"
            response += "The document may not contain information about these topics.\n\n"
            response += f"💡 **Suggested Topics** (found in document):\n"
            response += f"   {', '.join(top_topics)}\n\n"
            response += "💬 Try asking:\n"
            response += "   • 'summarize' - Get document overview\n"
            response += "   • 'list main points' - See key items\n"
            response += f"   • Questions about: {', '.join(top_topics[:5])}"
            
            return response
        
        # Keywords found but couldn't extract complete sentences
        # Try to find paragraphs containing the keywords
        paragraphs = document_text.split('\n\n')
        relevant_paragraphs = []
        
        for para in paragraphs:
            para_lower = para.lower()
            if any(kw in para_lower for kw in found_keywords):
                if len(para.strip()) > 50:
                    relevant_paragraphs.append(para.strip())
        
        if relevant_paragraphs:
            response = f"ℹ️ **Found references to**: {', '.join(found_keywords)}\n\n"
            response += "📄 **Relevant sections**:\n\n"
            for i, para in enumerate(relevant_paragraphs[:3], 1):
                # Truncate very long paragraphs
                display_para = para[:500] + "..." if len(para) > 500 else para
                response += f"{i}. {display_para}\n\n"
            return response.strip()
        
        # Last resort: show keyword occurrences
        response = f"⚠️ **Partial Match**: The document mentions {', '.join(found_keywords)}\n\n"
        response += "However, I couldn't extract complete information.\n\n"
        response += "💡 **Try**:\n"
        response += "   • Rephrasing your question\n"
        response += "   • Asking for 'summarize' to see document overview\n"
        response += "   • Being more specific about what you want to know"
        
        return response


# Global instance
qa_handler = SimpleQAHandler()
