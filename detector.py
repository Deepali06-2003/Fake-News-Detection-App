import re


class LightweightFakeNewsDetector:

    def __init__(self):
        self.risk_patterns = {
            'sensational_words': [
                'shocking', 'breaking', 'urgent', 'emergency', 'crisis',
                'unbelievable', 'miracle', 'secret', 'hidden truth',
                "they don't want you to know", 'mainstream media'
            ],
            'emotional_manipulation': [
                'outrageous', 'disgusting', 'horrifying', 'terrifying',
                "you won't believe", 'your jaw will drop'
            ],
            'conspiracy_indicators': [
                'deep state', 'global elite', 'false flag', 'cover-up',
                'suppressed evidence', 'wake up people'
            ],
            'certainty_claims': [
                '100% proven', 'scientific proof', 'definitely', 'absolutely',
                'without a doubt', 'undeniable truth'
            ]
        }

        self.credibility_keywords = {
            'high_credibility': [
                'study', 'research', 'experts', 'scientists', 'peer-reviewed'
            ],
            'medium_credibility': [
                'report', 'analysis', 'findings', 'according to'
            ],
            'low_credibility': [
                'rumor', 'allegedly', 'some say', 'many believe'
            ]
        }

    def extract_features(self, text):
        features = {}

        text_lower = text.lower()
        words = text.split()

        features['char_count'] = len(text)
        features['word_count'] = len(words)
        features['sentence_count'] = len(re.split(r'[.!?]+', text))

        for category, patterns in self.risk_patterns.items():
            count = 0

            for pattern in patterns:
                count += text_lower.count(pattern)

            features[f'{category}_count'] = count

        for level, keywords in self.credibility_keywords.items():
            count = 0

            for keyword in keywords:
                count += text_lower.count(keyword)

            features[f'{level}_score'] = count

        features['all_caps_ratio'] = (
            len(re.findall(r'\b[A-Z]{3,}\b', text))
            / max(1, features['word_count'])
        )

        features['exclamation_ratio'] = (
            text.count('!')
            / max(1, features['sentence_count'])
        )

        features['question_ratio'] = (
            text.count('?')
            / max(1, features['sentence_count'])
        )

        if words:
            features['avg_word_length'] = (
                sum(len(word) for word in words) / len(words)
            )
        else:
            features['avg_word_length'] = 0

        features['avg_sentence_length'] = (
            features['word_count']
            / max(1, features['sentence_count'])
        )

        return features

    def analyze_headline_body_consistency(self, headline, body):

        if not headline:
            return {
                'consistency_score': 1.0,
                'exaggeration_indicators': 0.0,
                'overlap_ratio': 1.0
            }

        headline_words = set(headline.lower().split())
        body_words = set(body.lower().split())

        overlap = (
            len(headline_words.intersection(body_words))
            / len(headline_words)
            if headline_words else 0
        )

        consistency_score = min(overlap * 2, 1.0)

        exaggeration_indicators = [
            'study shows' in headline.lower()
            and 'study' not in body.lower(),

            'proven' in headline.lower()
            and 'may' in body.lower(),

            'breakthrough' in headline.lower()
            and 'preliminary' in body.lower()
        ]

        exaggeration_score = (
            sum(exaggeration_indicators)
            / len(exaggeration_indicators)
        )

        return {
            'consistency_score': consistency_score,
            'exaggeration_indicators': exaggeration_score,
            'overlap_ratio': overlap
        }

    def find_risk_phrases(self, text):

        highlighted_text = text
        found_phrases = []

        for category, patterns in self.risk_patterns.items():

            for pattern in patterns:

                if pattern in text.lower():

                    found_phrases.append({
                        'phrase': pattern,
                        'category': category,
                        'risk_level': self._get_risk_level(category)
                    })

                    highlighted_text = re.sub(
                        f'({re.escape(pattern)})',
                        r'**\1**',
                        highlighted_text,
                        flags=re.IGNORECASE
                    )

        return highlighted_text, found_phrases

    def _get_risk_level(self, category):

        risk_levels = {
            'sensational_words': 'medium',
            'emotional_manipulation': 'high',
            'conspiracy_indicators': 'high',
            'certainty_claims': 'medium'
        }

        return risk_levels.get(category, 'low')

    def predict_credibility(self, text, headline=""):

        if not text.strip():
            return {
                'credibility_score': 0.5,
                'confidence': 0.0,
                'risk_analysis': {},
                'consistency_analysis': {},
                'feature_explanation': [],
                'risk_phrases': []
            }

        features = self.extract_features(text)

        risk_score = sum([
            features['sensational_words_count'] * 0.1,
            features['emotional_manipulation_count'] * 0.15,
            features['conspiracy_indicators_count'] * 0.2,
            features['certainty_claims_count'] * 0.1,
            features['all_caps_ratio'] * 0.15,
            features['exclamation_ratio'] * 0.1
        ])

        credibility_boost = sum([
            features['high_credibility_score'] * 0.2,
            features['medium_credibility_score'] * 0.1
        ])

        base_score = 0.5

        credibility_score = (
            base_score - risk_score + credibility_boost
        )

        credibility_score = max(
            0.0,
            min(1.0, credibility_score)
        )

        confidence = (
            min(features['word_count'] / 50, 1.0) * 0.8 + 0.2
        )

        consistency_analysis = (
            self.analyze_headline_body_consistency(
                headline,
                text
            )
        )

        if consistency_analysis['consistency_score'] < 0.3:
            credibility_score *= 0.7

        elif consistency_analysis['exaggeration_indicators'] > 0.5:
            credibility_score *= 0.8

        highlighted_text, risk_phrases = (
            self.find_risk_phrases(text)
        )

        feature_explanation = (
            self._generate_explanations(
                features,
                consistency_analysis
            )
        )

        return {
            'credibility_score': credibility_score,
            'confidence': confidence,
            'risk_analysis': features,
            'consistency_analysis': consistency_analysis,
            'feature_explanation': feature_explanation,
            'risk_phrases': risk_phrases,
            'highlighted_text': highlighted_text
        }

    def _generate_explanations(
        self,
        features,
        consistency_analysis
    ):

        explanations = []

        if features['sensational_words_count'] > 0:
            explanations.append(
                f"Contains {features['sensational_words_count']} "
                "sensational words that may exaggerate claims"
            )

        if features['emotional_manipulation_count'] > 0:
            explanations.append(
                f"Uses {features['emotional_manipulation_count']} "
                "emotional manipulation phrases"
            )

        if features['conspiracy_indicators_count'] > 0:
            explanations.append(
                f"Includes {features['conspiracy_indicators_count']} "
                "conspiracy theory indicators"
            )

        if features['certainty_claims_count'] > 0:
            explanations.append(
                f"Makes {features['certainty_claims_count']} "
                "absolute certainty claims"
            )

        if features['all_caps_ratio'] > 0.1:
            explanations.append(
                "Excessive use of ALL CAPS suggests sensationalism"
            )

        if features['exclamation_ratio'] > 0.5:
            explanations.append(
                "High exclamation mark usage indicates emotional tone"
            )

        if features['high_credibility_score'] > 0:
            explanations.append(
                f"Includes {features['high_credibility_score']} "
                "credible source references"
            )

        if consistency_analysis:

            if consistency_analysis['consistency_score'] < 0.3:
                explanations.append(
                    "Headline and body content show low consistency"
                )

            if consistency_analysis['exaggeration_indicators'] > 0:
                explanations.append(
                    "Possible exaggeration between headline and body"
                )

        if not explanations:
            explanations.append(
                "No major red flags detected in the text analysis"
            )

        return explanations