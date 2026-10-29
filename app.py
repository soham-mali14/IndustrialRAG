import streamlit as st


st.set_page_config(
    page_title="IndustrialRAG",
    page_icon="🏭",
    layout="wide",
)


def main() -> None:
    """Run the IndustrialRAG Phase 1 application."""

    st.title("🏭 IndustrialRAG")
    st.subheader("AI-Powered Industrial Intelligence Copilot")

    st.info("Phase 1 — Project Setup")

    st.markdown(
        """
        ### System Status

        | Component | Status |
        |---|---|
        | Project Setup | ✅ Ready |
        | Database | ⏳ Phase 2 |
        | Document Processing | ⏳ Phase 3 |
        | Embeddings + FAISS | ⏳ Phase 4 |
        | RAG | ⏳ Phase 5 |
        | LLM | ⏳ Phase 6 |
        | IoT / MQTT | ⏳ Future Phase |
        | Anomaly Detection | ⏳ Future Phase |
        | Predictive Maintenance | ⏳ Future Phase |
        """
    )

    st.warning(
        "AI-generated recommendations are for decision support only. "
        "Follow approved industrial procedures and consult qualified "
        "personnel before performing maintenance."
    )


if __name__ == "__main__":
    main()
