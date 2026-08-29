import streamlit as st
import pandas as pd

from detector import LightweightFakeNewsDetector


def main():

    st.set_page_config(
        page_title="Fake News Detector",
        page_icon="🔍",
        layout="wide"
    )

    st.title("Fake News Detection App")

    st.markdown(
        """
        Analyze news content for potential misinformation
        using local NLP analysis.
        """
    )

    detector = LightweightFakeNewsDetector()

    col1, col2 = st.columns([1, 1])

    with col1:

        st.subheader("Input Text")

        headline = st.text_input(
            "Headline (optional):",
            placeholder="Enter the news headline..."
        )

        news_text = st.text_area(
            "News Content:",
            height=200,
            placeholder="Paste the full news article or claim text here..."
        )

        analyze_button = st.button(
            "Analyze Credibility",
            type="primary"
        )

    with col2:

        st.subheader("Analysis Results")

        if analyze_button and news_text:

            with st.spinner("Analyzing content..."):

                result = detector.predict_credibility(
                    news_text,
                    headline
                )

                credibility = result['credibility_score']
                confidence = result['confidence']

                if credibility > 0.7:
                    label = "HIGH CREDIBILITY"
                    symbol = "YES"

                elif credibility > 0.4:
                    label = "MEDIUM CREDIBILITY"
                    symbol = "WARNING"

                else:
                    label = "LOW CREDIBILITY"
                    symbol = "NO"

                st.metric(
                    label="Credibility Score",
                    value=label,
                    delta=f"{credibility:.1%}"
                )

                st.progress(
                    confidence,
                    text=f"Analysis Confidence: {confidence:.1%}"
                )

                if result['risk_phrases']:

                    st.subheader("Risk Phrases Detected")

                    risk_df = pd.DataFrame(
                        result['risk_phrases']
                    )

                    st.dataframe(
                        risk_df,
                        use_container_width=True
                    )

                st.subheader(
                    "Analyzed Text with Risk Highlights"
                )

                st.markdown(
                    result['highlighted_text']
                )

        elif analyze_button and not news_text:

            st.error(
                "Please enter some text to analyze."
            )

        else:

            st.info(
                "Enter news content and click "
                "'Analyze Credibility' to begin."
            )

    if analyze_button and news_text:

        st.subheader("Analysis Explanation")

        col_exp1, col_exp2 = st.columns(2)

        with col_exp1:

            st.markdown("### Feature Analysis")

            for explanation in result['feature_explanation']:
                st.write(explanation)

            st.markdown("### Detailed Features")

            feature_data = {
                'Feature': list(
                    result['risk_analysis'].keys()
                ),
                'Value': list(
                    result['risk_analysis'].values()
                )
            }

            st.dataframe(
                pd.DataFrame(feature_data),
                use_container_width=True
            )

        with col_exp2:

            st.markdown("### Consistency Analysis")

            if headline and result['consistency_analysis']:

                cons = result['consistency_analysis']

                st.metric(
                    "Headline-Body Consistency",
                    f"{cons['consistency_score']:.1%}"
                )

                st.metric(
                    "Exaggeration Indicators",
                    f"{cons['exaggeration_indicators']:.1%}"
                )

                st.metric(
                    "Content Overlap",
                    f"{cons['overlap_ratio']:.1%}"
                )

            elif not headline:

                st.info(
                    "Add a headline for consistency analysis."
                )

            st.markdown("### Risk Pattern Summary")

            risk_categories = {
                'Sensational Language':
                    result['risk_analysis'].get(
                        'sensational_words_count', 0
                    ),

                'Emotional Manipulation':
                    result['risk_analysis'].get(
                        'emotional_manipulation_count', 0
                    ),

                'Conspiracy Indicators':
                    result['risk_analysis'].get(
                        'conspiracy_indicators_count', 0
                    ),

                'Absolute Claims':
                    result['risk_analysis'].get(
                        'certainty_claims_count', 0
                    )
            }

            for category, count in risk_categories.items():

                if count > 0:
                    st.write(
                        f"{category}: {count} instances"
                    )

    st.markdown("---")

    st.subheader("How This Analysis Works")

    col1, col2, col3 = st.columns(3)

    with col1:

        st.markdown(
            """
            ### Linguistic Analysis

            - Risk Pattern Detection
            - Structural Analysis
            - Credibility Indicators
            """
        )

    with col2:

        st.markdown(
            """
            ### Local Processing

            - No External Calls
            - Privacy Focused
            - Lightweight Analysis
            """
        )

    with col3:

        st.markdown(
            """
            ### Limitations

            - Pattern-based analysis
            - Limited context awareness
            - Not a replacement for fact-checking
            """
        )


if __name__ == "__main__":
    main()