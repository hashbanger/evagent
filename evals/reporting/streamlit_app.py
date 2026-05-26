import streamlit as st
import json

st.title("Agent Evaluation Dashboard")

with open("results/final_results.json") as f:
    data = json.load(f)

for result in data:

    st.divider()

    st.subheader(f"Test Case #{result['test_case_id']}")

    st.write("### Query")
    st.code(result["query"])

    st.write("### Expected Tool")
    st.code(result["expected_tool"])

    st.write("### Used Tools")
    st.code(result["used_tools"])

    st.write("### Final Response")
    st.success(result["final_response"])

    st.write("### Metrics")
    st.json(result["metrics"])

    with st.expander("View Full Trace"):
        st.json(result["trace"])
