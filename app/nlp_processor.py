import re
import nltk
import os
from nltk.tokenize import sent_tokenize, word_tokenize
from nltk.corpus import stopwords
from textblob import TextBlob
from langdetect import detect, DetectorFactory

# Set NLTK data path for Vercel
nltk_data_dir = os.path.join(os.path.expanduser('~'), 'nltk_data')
if os.path.exists(nltk_data_dir):
    nltk.data.path.append(nltk_data_dir)

# Download required NLTK data with better error handling
def download_nltk_data():
    """Download NLTK data safely"""
    try:
        nltk.data.find('tokenizers/punkt')
    except LookupError:
        try:
            nltk.download('punkt', quiet=True)
        except Exception as e:
            print(f"NLTK punkt download warning: {e}")
    
    try:
        nltk.data.find('corpora/stopwords')
    except LookupError:
        try:
            nltk.download('stopwords', quiet=True)
        except Exception as e:
            print(f"NLTK stopwords download warning: {e}")

# Try to download data
try:
    download_nltk_data()
except Exception as e:
    print(f"NLTK initialization warning: {e}")

# Set seed for language detection
try:
    DetectorFactory.seed = 0
except:
    pass

class NLPProcessor:
    """Core NLP processing engine"""
    
    @staticmethod
    def detect_language(text):
        """Detect language of text"""
        try:
            lang = detect(text)
            return lang
        except:
            return 'en'
    
    @staticmethod
    def tokenize_sentences(text):
        """Tokenize text into sentences"""
        return sent_tokenize(text)
    
    @staticmethod
    def tokenize_words(text):
        """Tokenize text into words"""
        return word_tokenize(text)
    
    @staticmethod
    def detect_tone(text):
        """Detect tone of text: formal, casual, emotional"""
        blob = TextBlob(text)
        polarity = blob.sentiment.polarity
        subjectivity = blob.sentiment.subjectivity
        
        # Tone detection logic
        formal_indicators = ['therefore', 'thus', 'moreover', 'furthermore', 'consequently', 'hereby']
        casual_indicators = ['gonna', 'wanna', 'yeah', 'awesome', 'cool', 'lol', 'btw']
        emotional_indicators = ['!', '!!!', '?', '??', 'love', 'hate', 'amazing', 'terrible']
        
        text_lower = text.lower()
        
        formal_score = sum(1 for indicator in formal_indicators if indicator in text_lower)
        casual_score = sum(1 for indicator in casual_indicators if indicator in text_lower)
        emotional_score = sum(1 for indicator in emotional_indicators if indicator in text_lower)
        
        # Also consider polarity
        if emotional_score > 0:
            emotional_score += 2
        
        scores = {
            'formal': formal_score,
            'casual': casual_score,
            'emotional': emotional_score
        }
        
        if max(scores.values()) == 0:
            # Default based on polarity and subjectivity
            if subjectivity > 0.6:
                return {'tone': 'emotional', 'confidence': 0.5}
            elif polarity > 0:
                return {'tone': 'casual', 'confidence': 0.5}
            else:
                return {'tone': 'formal', 'confidence': 0.5}
        
        detected_tone = max(scores, key=scores.get)
        confidence = scores[detected_tone] / max(sum(scores.values()), 1)
        
        return {
            'tone': detected_tone,
            'confidence': min(confidence, 1.0),
            'scores': scores
        }
    
    @staticmethod
    def calculate_readability_score(text):
        """Calculate readability score (Flesch-Kincaid)"""
        sentences = sent_tokenize(text)
        words = word_tokenize(text)
        
        if len(sentences) == 0 or len(words) == 0:
            return 0
        
        # Syllable counting (simplified)
        def count_syllables(word):
            word = word.lower()
            count = 0
            vowels = "aeiouy"
            previous_was_vowel = False
            for char in word:
                is_vowel = char in vowels
                if is_vowel and not previous_was_vowel:
                    count += 1
                previous_was_vowel = is_vowel
            
            if word.endswith("e"):
                count -= 1
            if word.endswith("le") and len(word) > 2 and word[-3] not in vowels:
                count += 1
            if count == 0:
                count = 1
            return count
        
        syllables = sum(count_syllables(word) for word in words if len(word) > 0)
        
        # Flesch-Kincaid Grade Level
        fk_score = (0.39 * len(words) / len(sentences) + 
                   11.8 * syllables / len(words) - 15.59)
        
        # Normalize to 0-100 scale
        score = max(0, min(100, (100 - fk_score * 2)))
        return score
    
    @staticmethod
    def detect_ai_content_probability(text):
        """Estimate probability of AI-generated content (0-1)"""
        # Simple heuristics for AI content detection
        ai_markers = {
            'repetitive_patterns': 0,
            'perfect_grammar': 0,
            'generic_phrases': 0,
            'lack_emotion': 0,
            'structured_format': 0
        }
        
        # Check for generic phrases
        generic_phrases = [
            'in conclusion', 'furthermore', 'as mentioned', 'in addition',
            'it is important to note', 'it is worth noting', 'to summarize',
            'the following', 'in order to', 'please feel free'
        ]
        
        text_lower = text.lower()
        for phrase in generic_phrases:
            if phrase in text_lower:
                ai_markers['generic_phrases'] += 1
        
        # Check for perfect grammar (use TextBlob)
        blob = TextBlob(text)
        if blob.sentiment.subjectivity < 0.3:
            ai_markers['lack_emotion'] += 1
        
        # Check for structured format
        lines = text.split('\n')
        if len(lines) > 3:
            ai_markers['structured_format'] += 1
        
        # Check for repetitive patterns
        words = text_lower.split()
        if len(words) > 10:
            word_freq = {}
            for word in words:
                word_freq[word] = word_freq.get(word, 0) + 1
            avg_freq = sum(word_freq.values()) / len(word_freq)
            if avg_freq > 1.5:
                ai_markers['repetitive_patterns'] += 2
        
        # Calculate overall probability
        total_score = sum(ai_markers.values())
        max_possible = 10
        probability = min(total_score / max_possible, 1.0)
        
        return {
            'probability': probability,
            'markers': ai_markers,
            'is_likely_ai': probability > 0.6
        }
    
    @staticmethod
    def get_robotic_sentences(text):
        """Identify robotic/AI-sounding sentences"""
        sentences = sent_tokenize(text)
        robotic_sentences = []
        
        for i, sentence in enumerate(sentences):
            # Calculate how robotic this sentence sounds
            blob = TextBlob(sentence)
            subjectivity = blob.sentiment.subjectivity
            
            # Robotic indicators
            generic_phrase_count = sum(1 for phrase in [
                'in conclusion', 'furthermore', 'in addition', 'as mentioned',
                'it is important', 'to summarize'
            ] if phrase.lower() in sentence.lower())
            
            # Short and generic sentences are more robotic
            words = len(sentence.split())
            exclamations = sentence.count('!')
            questions = sentence.count('?')
            
            robotic_score = 0
            if subjectivity < 0.2:
                robotic_score += 2
            if generic_phrase_count > 0:
                robotic_score += generic_phrase_count * 1.5
            if words < 5 and generic_phrase_count == 0:
                robotic_score -= 1
            if exclamations > 0 or questions > 0:
                robotic_score -= 1
            
            robotic_score = max(0, robotic_score)
            
            if robotic_score > 1:
                robotic_sentences.append({
                    'sentence': sentence,
                    'robotic_score': robotic_score,
                    'index': i
                })
        
        return robotic_sentences
