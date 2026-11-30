import streamlit as st

st.title("About and Method")

st.header("Purpose")
st.write(
    "This app compares UPI payment growth with GST return filing growth across "
    "36 Indian states and union territories, from 2018 Q1 to 2024 Q4. "
    "It shows where the two moved apart. It does not explain why."
)

st.header("Data sources")
st.markdown(
    "- **UPI:** PhonePe Pulse, state-level transaction counts and amounts, by calendar quarter.\n"
    "- **GST:** NDAP (National Data and Analytics Platform), GSTR-1 and GSTR-3B filing counts by state and month. Months are summed into calendar quarters.\n"
    "- **Inflation:** CPI_SOURCE_NAME_HERE, converted to state-level yearly inflation by quarter.\n"
    "- **Map:** state boundaries built from the district file in the `udit-001/india-maps-data` repository. Please check its licence before reuse."
)

st.header("How the numbers are made")
st.markdown(
    "- **UPI growth:** UPI amount compared with the same quarter one year earlier, in percent.\n"
    "- **GST growth:** GSTR-3B returns filed, compared with the same quarter one year earlier, in percent.\n"
    "- **Real growth:** UPI growth minus CPI inflation. It is approximate.\n"
    "- **Divergence score:** the UPI growth z-score minus the GST growth z-score. "
    "A z-score compares a state with the other states in the same quarter.\n"
    "- **Flagged:** the score is above 1.5 or below -1.5. "
    "A score shown as exactly 1.5 or -1.5 can still be flagged.\n"
    "- **Large drop:** a state-quarter where UPI amount fell more than 30% from the previous quarter."
)

st.header("Rules for missing data")
st.markdown(
    "- Missing values are never filled. Empty means unknown, not zero.\n"
    "- Charts show a gap and cards show `No data`.\n"
    "- Ladakh has no CPI data and no GST data before 2020. "
    "Arunachal Pradesh has no CPI values.\n"
    "- 2020 Q2 and 2021 Q2 have no CPI values for almost every state."
)

st.header("Limitations")
st.markdown(
    "1. **Association, not causation.** A gap between two measures does not show that one caused the other.\n"
    "2. **PhonePe is about 45% of UPI volume.** It is not all UPI activity.\n"
    "3. **GST registration state is not the spending state.**\n"
    "4. **GST data is filing counts, not rupees.**\n"
    "5. **The data ends at 2024 Q4.**\n"
    "6. **Real growth is approximate.**\n"
    "7. **Growth of small states is unstable.** A small earlier value can make growth look very large.\n"
    "8. **One flag is common.** About 20% of scored state-quarters are flagged, "
    "so many flagged quarters in one state matter more than one flag."
)

st.header("What this shows and what it does not")
st.markdown(
    "- It shows which states and quarters had UPI growth and GST filing growth far apart.\n"
    "- It does not show the reason for any gap.\n"
    "- It does not show that any data is wrong or that any state behaved unusually.\n"
    "- Use a flag as a place to look further, not as a finding by itself."
)