import os
import random
import re
from textblob import TextBlob

# Optional OpenAI import
try:
    import openai
except ImportError:
    openai = None

class TextHumanizer:
    """AI-powered text humanization engine"""
    
    def __init__(self, api_key=None, use_openai=True):
        self.api_key = api_key
        self.use_openai = use_openai and openai is not None
        if api_key and openai is not None:
            openai.api_key = api_key
    
    def humanize(self, text, tone='professional', language='en'):
        """Main humanization function"""
        # Apply transformations in optimal order - most aggressive first
        humanized = self._correct_grammar(text)
        humanized = self._replace_ai_words(humanized)  # Early AI words pass
        humanized = self._reduce_sentence_complexity(humanized)
        humanized = self._improve_passive_voice(humanized)
        humanized = self._replace_robotic_phrases(humanized)
        humanized = self._replace_common_words(humanized)  # Additional common word replacements
        humanized = self._remove_redundancy(humanized)
        humanized = self._improve_sentence_flow(humanized)
        humanized = self._apply_tone(humanized, tone)
        humanized = self._vary_sentence_structure(humanized)
        humanized = self._add_natural_expressions(humanized, tone)
        humanized = self._fix_spacing(humanized)
        
        return humanized
    
    def _reduce_sentence_complexity(self, text):
        """Break down long and complex sentences into simpler ones"""
        sentences = re.split(r'(?<=[.!?])\s+', text)
        simplified = []
        
        for sentence in sentences:
            if not sentence.strip():
                continue
                
            # If sentence is too long, try to break it down
            words = sentence.split()
            if len(words) > 30:
                # Split on conjunctions
                if ' and ' in sentence:
                    parts = re.split(r'\s+and\s+', sentence, flags=re.IGNORECASE)
                    for part in parts:
                        if part.strip():
                            # Capitalize first letter of new sentences
                            part = part.strip()
                            if not part.endswith(('.', '!', '?')):
                                part += '.'
                            simplified.append(part)
                    continue
                
                # Split on commas
                if ', ' in sentence:
                    parts = sentence.split(', ')
                    for i, part in enumerate(parts):
                        part = part.strip()
                        if i == 0:
                            if not part.endswith(('.', '!', '?')):
                                part += '.'
                        else:
                            # Capitalize first letter
                            if part and part[0].islower():
                                part = part[0].upper() + part[1:]
                            if not part.endswith(('.', '!', '?')):
                                part += '.'
                        simplified.append(part)
                    continue
            
            simplified.append(sentence)
        
        return ' '.join(simplified)
    
    def _improve_passive_voice(self, text):
        """Convert passive voice to active voice where possible"""
        # Patterns for passive voice: more conservative approach
        passive_patterns = [
            # "was/is + past participle by agent" patterns
            (r'\bwas\s+(broken|fixed|made|built|created|designed|written|developed)\s+by\s+the\s+(\w+)', r'The \2 \1'),
            (r'\bis\s+(being\s+)?developed\s+by\s+the\s+(\w+)', r'The \2 are developing it'),
        ]
        
        result = text
        for pattern, replacement in passive_patterns:
            result = re.sub(pattern, replacement, result, flags=re.IGNORECASE)
        
        return result
    
    def _replace_ai_words(self, text):
        """Replace common AI/robotic words and phrases"""
        replacements = [
            # Formal speech patterns
            (r'\bshall\b', 'will'),
            (r'\bthus\b', 'so'),
            (r'\bhence\b', 'so'),
            (r'\btherewithal\b', 'with that'),
            (r'\bnotwithstanding\b', 'despite'),
            (r'\bhashtag\s+#\w+', 'the '),
            (r'\bplease\s+note\b', 'remember'),
            (r'\bplease\s+be\s+advised\b', 'heads up'),
            (r'\bwe\s+would\s+like\s+to\s+emphasize\b', 'we want to emphasize'),
            
            # Complex verb structures 
            (r'\butilization\s+of\b', 'using'),
            (r'\bimplementation\s+of\b', 'implementing'),
            (r'\badministration\s+of\b', 'running'),
            (r'\butilize\b', 'use'),
            (r'\badminister\b', 'run'),
            (r'\bemploy\b', 'use'),
            
            # Softening language
            (r'\bIt\s+appears\s+that\b', 'It looks like'),
            (r'\bIt\s+seems\s+that\b', 'It seems like'),
            (r'\bOne\s+could\s+argue\b', 'You could argue'),
            (r'\bIt\s+is\s+clear\s+that\b', 'Clearly,'),
            (r'\bIt\s+is\s+evident\s+that\b', 'Clearly,'),
            (r'\bIt\s+is\s+true\s+that\b', "It's true that"),
            (r'\bIt\s+is\s+a\s+fact\b', "It's a fact"),
            (r'\bThe\s+fact\s+of\s+the\s+matter\b', "The truth is"),
            
            # Common filler phrases
            (r'\bLast\s+but\s+not\s+least\b', 'Finally,'),
            (r'\bNeedless\s+to\s+say\b', 'Obviously,'),
            (r'\bIt\s+goes\s+without\s+saying\b', 'Obviously,'),
            (r'\bwithout\s+a\s+doubt\b', 'definitely'),
            (r'\bForall\s+intents\s+and\s+purposes\b', 'basically'),
            (r'\bCurrently,?\b', 'Right now,'),
            (r'\bPreviously,?\b', 'Before,'),
            (r'\bsubsequently,?\b', 'Then,'),
            (r'\bImmediately,?\b', 'Right away,'),
            
            # Intensifiers that sound robotic
            (r'\babsolutely\b', 'definitely'),
            (r'\bcertainly\b', 'sure'),
            (r'\bundoubtedly\b', 'clearly'),
            (r'\bobviously\b', 'clearly'),
            (r'\bunquestionably\b', 'definitely'),
            (r'\bundeniably\b', 'definitely'),
            (r'\bincredibly\b', 'very'),
            (r'\bexceedingly\b', 'very'),
            (r'\bpreeminently\b', 'mainly'),
            (r'\bfact of the matter\b', 'truth'),
            (r'\bbottom line\b', 'point'),
            (r'\bto be honest\b', 'honestly'),
            (r'\bto be frank\b', 'frankly'),
            
            # Verbose constructions
            (r'\ba number of\b', 'many'),
            (r'\ba majority of\b', 'most'),
            (r'\bby virtue of\b', 'because'),
            (r'\bin the course of\b', 'during'),
            (r'\bthrough the use of\b', 'using'),
        ]
        
        result = text
        for pattern, replacement in replacements:
            result = re.sub(pattern, replacement, result, flags=re.IGNORECASE)
        
        return result
    
    def _replace_robotic_phrases(self, text):
        """Replace common robotic/AI phrases with natural ones - most aggressive stage"""
        replacements = [
            # Ultimate phrases
            (r'\bAs a matter of fact[,;]?', 'Actually,'),
            (r'\bIn conclusion[,;]?', 'So,'),
            (r'\bTo summarize[,;]?', 'In short,'),
            (r'\bIt is worth noting that\b', "It's worth noting"),
            (r'\bIt is important to note that\b', 'Remember,'),
            (r'\bIt should be noted that\b', 'Remember,'),
            (r'\bIt is notable that\b', "That's worth mentioning"),
            (r'\bIt is noteworthy\b', 'Worth noting'),
            (r'\bIn the context of\b', "When it comes to"),
            (r'\bWith respect to\b', 'About'),
            (r'\bWith regard to\b', 'About'),
            
            # Connectors that sound stiff
            (r'\bFurthermore[,;]?', 'Plus,'),
            (r'\bMoreover[,;]?', 'Also,'),
            (r'\bAdditionally[,;]?', 'And,'),
            (r'\bIn addition[,;]?', 'Plus,'),
            (r'\bAlso[,;]?\b', 'Plus,'),
            (r'\bLikewise[,;]?', 'Similarly,'),
            (r'\bSimilarly[,;]?', 'Like,'),
            
            # Cause/effect relationships
            (r'\bIn order to\b', 'to'),
            (r'\bin order that\b', 'so'),
            (r'\bdue to the fact that\b', 'because'),
            (r'\bin the event that\b', 'if'),
            (r'\bin case that\b', 'if'),
            (r'\bas long as\b', 'if'),
            (r'\bprovided that\b', 'if'),
            
            # Time references
            (r'\bat the present time\b', 'now'),
            (r'\bat the current time\b', 'now'),
            (r'\bfor the reason that\b', 'since'),
            (r'\bfor the purpose of\b', 'to'),
            
            # Ability/capacity
            (r'\bis able to\b', 'can'),
            (r'\bhas the ability to\b', 'can'),
            (r'\bhas the capacity to\b', 'can'),
            (r'\bmakes use of\b', 'uses'),
            (r'\bmake use of\b', 'use'),
            
            # Historical/conditional
            (r'\bwas the case that\b', 'is that'),
            (r'\bcould be the case\b', 'might be true'),
            
            # Introductory phrases
            (r'\bIn light of\b', 'Given'),
            (r'\bIn view of\b', 'Given'),
            (r'\bTaking into account\b', 'Given'),
            (r'\bConsidering that\b', 'Since'),
            (r'\bOn the subject of\b', 'About'),
            (r'\bregarding the fact that\b', 'because'),
            (r'\baccording to\s+our\s+analysis\b', 'based on what we found'),
            
            # Conclusion phrases 
            (r'\bThe fact of the matter is that\b', 'The truth is'),
            (r'\bThe\s+bottom\s+line\s+is\s+that\b', 'The point is'),
            (r'\bIn essence,?\b', 'Basically,'),
            (r'\bEssentially,?\b', 'Basically,'),
            (r'\bHence,?\b', 'So,'),
            (r'\bTherefore,?\b', 'So,'),
            (r'\bThus,?\b', 'So,'),
            (r'\bAccordingly,?\b', 'So,'),
            (r'\bConsequently,?\b', 'So,'),
            
            # Time/sequence
            (r'\bat this point in time\b', 'now'),
            (r'\bprior\s+to\b', 'before'),
            (r'\bsubsequent\s+to\b', 'after'),
            (r'\bfollowing\s+which\b', 'then'),
            (r'\bneeds to be\b', 'should be'),
            
            # Qualifiers
            (r'\balls things considered\b', 'overall'),
            (r'\bby and large\b', 'mostly'),
            (r'\bon the whole\b', 'overall'),
            (r'\bto some extent\b', 'somewhat'),
            (r'\bthe vast majority of\b', 'most'),
            (r'\bthe majority of\b', 'most'),
            (r'\ba large number of\b', 'many'),
            (r'\ba small number of\b', 'few'),
            
            # Unnecessary phrases
            (r'\bIt is\b', 'It\'s'),
            (r'\bI would argue\b', 'I think'),
            (r'\bI would contend\b', 'I think'),
            (r'\bOne might argue\b', 'You could say'),
        ]
        
        result = text
        for pattern, replacement in replacements:
            result = re.sub(pattern, replacement, result, flags=re.IGNORECASE)
        
        return result
    
    def _remove_redundancy(self, text):
        """Remove redundant words and phrases"""
        redundancies = {
            r'very\s+very': 'very',
            r'really\s+really': 'really',
            r'absolutely\s+(true|correct|right)': r'\1',
            r'completely\s+unique': 'unique',
            r'free\s+gift': 'gift',
            r'past\s+history': 'history',
            r'final\s+outcome': 'outcome',
            r'true\s+facts': 'facts',
            r'at the end of the day': 'ultimately',
            r'first and foremost': 'first',
        }
        
        result = text
        for pattern, replacement in redundancies.items():
            result = re.sub(pattern, replacement, result, flags=re.IGNORECASE)
        
        return result
    
    def _replace_common_words(self, text):
        """Replace common overly formal or robotic words that weren't caught earlier"""
        replacements = [
            (r'\bsignificantly\b', 'a lot'),
            (r'\bsubstantially\b', 'a lot'),
            (r'\bconsiderably\b', 'quite a bit'),
            (r'\bmarkedly\b', 'clearly'),
            (r'\bnotably\b', 'notably'),
            (r'\bparticularly\b', 'especially'),
            (r'\bespecially\b', 'especially'),
            (r'\bprimarily\b', 'mainly'),
            (r'\bprincipal\b', 'main'),
            (r'\bsecondary\b', 'less important'),
            (r'\bsucceed\b', 'work'),
            (r'\bsuccumbed\b', 'gave in'),
            (r'\bdevise\b', 'come up with'),
            (r'\bprocure\b', 'get'),
            (r'\bsubsequent\b', 'next'),
            (r'\bpreceding\b', 'previous'),
            (r'\bconsecrated\b', 'dedicated'),
            (r'\bantequated\b', 'outdated'),
            (r'\bascertain\b', 'find out'),
            (r'\bdetermine\b', 'figure out'),
            (r'\bcomprehensive\b', 'complete'),
            (r'\bdifficult\b', 'hard'),
            (r'\bfacilitate\b', 'help'),
            (r'\badverse\b', 'bad'),
            (r'\bbeneficial\b', 'good'),
            (r'\bpernicious\b', 'harmful'),
            (r'\bminuscule\b', 'tiny'),
            (r'\bcompendium\b', 'summary'),
            (r'\bvocabulary\b', 'words'),
            (r'\baccomplished\b', 'done'),
            (r'\badopt\b', 'take up'),
            (r'\bcreate\b', 'make'),
            (r'\benter\b', 'go into'),
            (r'\bipso facto\b', 'automatically'),
            (r'\bsubjugate\b', 'overcome'),
            (r'\bdemonstrate\b', 'show'),
            (r'\billustrate\b', 'show'),
            (r'\bexemplify\b', 'show'),
            (r'\bindicate\b', 'show'),
            (r'\bsuggests\b', 'implies'),
            (r'\breveals\b', 'shows'),
            (r'\bdisplays\b', 'shows'),
            (r'\bevinces\b', 'shows'),
        ]
        
        result = text
        for pattern, replacement in replacements:
            result = re.sub(pattern, replacement, result, flags=re.IGNORECASE)
        
        return result
    
    def _improve_sentence_flow(self, text):
        """Improve transitions between sentences"""
        # Replace stiff transitions
        transitions = [
            (r'\bHowever[,;]', 'But,'),
            (r'\bTherefore[,;]', 'So,'),
            (r'\bThus[,;]', 'This means'),
            (r'\bAccordingly[,;]', 'That said,'),
            (r'\bConsequently[,;]', 'As a result,'),
            (r'\bIn other words[,;]', 'Put simply,'),
            (r'\bTo put it another way[,;]', 'Or,'),
            (r'\bNonetheless[,;]', 'Still,'),
            (r'\bBy contrast[,;]', 'On the other hand,'),
        ]
        
        result = text
        for pattern, replacement in transitions:
            result = re.sub(pattern, replacement, result, flags=re.IGNORECASE)
        
        return result
    
    def _apply_tone(self, text, tone='professional'):
        """Apply specific tone to text"""
        if tone == 'professional':
            replacements = {
                r'\bgonna\b': 'going to',
                r'\bwanna\b': 'want to',
                r'\byep\b': 'yes',
                r'\bnope\b': 'no',
                r'\bhaha\b': ' appreciate that',
                r'\bomg\b': 'that is significant',
                r'\blol\b': '',
                r'\bthanks\b': 'thank you',
                r'\bcuz\b': 'because',
                r'\baight\b': 'alright',
            }
        elif tone == 'friendly':
            replacements = {
                r'\b(must|shall)\b': 'should',
                r'\bjust\s+wanted\s+to': 'wanted to',
                r'\bcannot\b': 'can\'t',
                r'\bwill\s+not\b': 'won\'t',
                r'\bdid\s+not\b': 'didn\'t',
                r'\bdo\s+not\b': 'don\'t',
                r'\bdoes\s+not\b': 'doesn\'t',
            }
        elif tone == 'romantic':
            replacements = {
                r'\blike\b': 'adore',
                r'\bgood\b': 'wonderful',
                r'\bad\b': 'unfortunate',
                r'\bthink\b': 'believe',
                r'\bfeel\b': 'sense',
                r'\bnice\b': 'lovely',
                r'\bbeautiful\b': 'stunning',
            }
        else:
            replacements = {}
        
        result = text
        for pattern, replacement in replacements.items():
            result = re.sub(pattern, replacement, result, flags=re.IGNORECASE)
        
        return result
    
    def _vary_sentence_structure(self, text):
        """Vary sentence structure to avoid monotony"""
        sentences = re.split(r'(?<=[.!?])\s+', text)
        varied = []
        
        for i, sentence in enumerate(sentences):
            if not sentence.strip():
                continue
            
            # Occasionally add transition words for variety
            if i > 0 and random.random() > 0.7:
                transitions = ['Meanwhile,', 'Interestingly,', 'Notably,', 'Importantly,']
                if sentence[0].isupper() and not any(sentence.lower().startswith(t.lower()) for t in transitions):
                    sentence = random.choice(transitions) + ' ' + sentence[0].lower() + sentence[1:]
            
            varied.append(sentence)
        
        return ' '.join(varied)
    
    def _add_natural_expressions(self, text, tone='professional'):
        """Add natural conversational elements based on tone"""
        if tone == 'friendly':
            # Add some casual expressions
            additions = [
                (r'\bI\s+think\b', 'I\'ve got to say, I think'),
                (r'\bWhat I mean is\b', 'What I\'m saying is'),
                (r'\bYou\s+should\b', 'You should'),  # Leave as-is, will be handled elsewhere
            ]
            
            result = text
            for pattern, replacement in additions:
                result = re.sub(pattern, replacement, result, flags=re.IGNORECASE)
            
            return result
        elif tone == 'romantic':
            additions = [
                (r'\bI\s+love\b', 'I absolutely adore'),
                (r'\bIt\s+is\b', 'It\'s'),
                (r'\bI\s+think\b', 'I truly believe'),
            ]
            
            result = text
            for pattern, replacement in additions:
                result = re.sub(pattern, replacement, result, flags=re.IGNORECASE)
            
            return result
        else:
            return text
    
    
    def _correct_grammar(self, text):
        """Apply grammar corrections using TextBlob"""
        try:
            blob = TextBlob(text)
            corrected = str(blob.correct())
            return corrected
        except:
            return text
    
    def _fix_spacing(self, text):
        """Fix spacing issues from replacements"""
        # Remove extra spaces
        text = re.sub(r'\s+', ' ', text)
        # Fix spacing around punctuation
        text = re.sub(r'\s+([,.!?;:])', r'\1', text)
        return text.strip()
    
    def real_time_rewrite(self, text, tone='professional'):
        """Real-time sentence rewriting with streaming"""
        sentences = re.split(r'(?<=[.!?])\s+', text)
        rewritten = []
        
        for sentence in sentences:
            if sentence.strip():
                rewritten_sentence = self._rewrite_sentence(sentence, tone)
                rewritten.append(rewritten_sentence)
        
        return ' '.join(rewritten)
    
    def _rewrite_sentence(self, sentence, tone):
        """Rewrite a single sentence"""
        # Apply advanced rewrites based on tone
        if tone == 'professional':
            replacements = {
                r'\blike\b': 'such as',
                r'\bkind of\b': 'somewhat',
                r'\breally\b': 'quite',
                r'\bvery\b': 'extremely',
                r'\ba lot of\b': 'numerous',
                r'\bunfortunately\b': 'regrettably',
                r'\bbasically\b': 'essentially',
                r'\bstuff\b': 'matters',
                r'\bthing\b': 'issue',
                r'\bthings\b': 'items',
            }
        elif tone == 'friendly':
            replacements = {
                r'\bshall\b': 'will',
                r'\bmust\b': 'should',
                r'\bcannot\b': 'can\'t',
                r'\bwill\s+not\b': 'won\'t',
                r'\bdo\s+not\b': 'don\'t',
                r'\bI\s+think\b': 'I reckon',
                r'\bIt\s+is\b': 'It\'s',
            }
        elif tone == 'romantic':
            replacements = {
                r'\bgood\b': 'beautiful',
                r'\bnice\b': 'lovely',
                r'\blike\b': 'cherish',
                r'\blove\b': 'adore',
                r'\bbeautiful\b': 'exquisite',
                r'\bI\s+think\b': 'I feel',
                r'\bIt\s+is\b': 'It\'s so',
            }
        else:
            replacements = {}
        
        result = sentence
        for pattern, replacement in replacements.items():
            result = re.sub(pattern, replacement, result, flags=re.IGNORECASE)
        
        return result
    
    
    def use_openai_api(self, text, tone='professional'):
        """Use OpenAI API for advanced humanization"""
        # If openai is not available, use fallback
        if openai is None:
            return self.humanize(text, tone)
        
        try:
            prompt = f"""Please rewrite the following text in a {tone} tone. Make it sound more natural and human-like while maintaining the original meaning. 
            
Text: {text}

Rewritten text:"""
            
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are an expert text editor who makes AI-generated or robotic text sound more natural and human-like."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1000,
                temperature=0.7
            )
            
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"OpenAI API error: {e}")
            return self.humanize(text, tone)
