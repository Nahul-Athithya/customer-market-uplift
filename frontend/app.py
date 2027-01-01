import requests
import streamlit as st


API_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="Customer Intelligence", page_icon="📊", layout="centered")
st.title("Customer Intelligence")
st.write("Look up a customer and view their available profile and conversion probability.")

with st.form("customer_lookup"):
    customer_id = st.text_input("Customer ID", placeholder="For example: CUST000001")
    submitted = st.form_submit_button("Look up customer", type="primary")

if submitted:
    customer_id = customer_id.strip()
    if not customer_id:
        st.warning("Enter a customer ID to continue.")
    else:
        try:
            response = requests.get(
                f"{API_URL.rstrip('/')}/customers/{customer_id}", timeout=10
            )
            if response.status_code == 404:
                st.error("Customer not found. Check the ID and try again.")
            else:
                response.raise_for_status()
                customer = response.json()
                st.subheader(f"Customer {customer['customer_id']}")
                st.caption(customer["name"])

                left, right = st.columns(2)
                left.metric("Purchase history (aggregate)", f"{customer['purchase_history']:.2f}")
                right.metric("Conversion probability", f"{customer['conversion_probability']:.1%}")
                st.write(f"**Last purchase channel:** {customer['last_purchase_channel']}")
                st.write(f"**Previously used offer:** {customer['previously_used_offer']}")
                st.write(f"**Customer segment:** {customer['customer_segment']}")
                st.caption(customer["history_note"])
                st.caption(customer["channel_note"])
        except requests.RequestException as exc:
            detail = ""
            if getattr(exc, "response", None) is not None:
                try:
                    detail = exc.response.json().get("detail", "")
                except ValueError:
                    pass
            st.error(detail or f"Could not reach the API at {API_URL}. Start the backend and try again.")
