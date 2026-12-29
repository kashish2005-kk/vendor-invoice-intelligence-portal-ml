import base64

import streamlit as st
import asyncio
import sys

if sys.platform.startswith("win"):
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

# Works whether your folder is named "Inference" or "inference"
try:
    from Inference.predict_freight import predict_freight_cost
    from Inference.predict_invoice_flag import predict_invoice_flag
except ModuleNotFoundError as error:
    if not (error.name or "").startswith("Inference"):
        raise
    from Inference.predict_freight import predict_freight_cost
    from Inference.predict_invoice_flag import predict_invoice_flag


st.set_page_config(
    page_title="Vendor Invoice Intelligence Portal",
    page_icon="📦",
    layout="wide",
)

# Custom blocks set their own text and background colours,
# so they stay readable in both light and dark themes.
st.markdown(
    """
<style>
/* Ledger-paper texture: see-through, so it suits light and dark themes */
.stApp {
    background-image:
        radial-gradient(rgba(31,122,140,.22) 1px, transparent 1.6px),
        linear-gradient(rgba(31,122,140,.09) 1px, transparent 1px),
        linear-gradient(90deg, rgba(31,122,140,.09) 1px, transparent 1px),
        linear-gradient(160deg, rgba(31,122,140,.12), transparent 45%, rgba(242,169,59,.12));
    background-size: 14px 14px, 56px 56px, 56px 56px, 100% 100%;
    background-attachment: fixed;
}
[data-testid="stHeader"] {background: transparent;}
.block-container {max-width: 1080px; padding-top: 3rem;}
.hero {background: #123047; color: #fff; border-radius: 14px; padding: 2rem 2.2rem; border-bottom: 8px solid #F2A93B;}
.hero h1 {color: #fff; font-size: 2.1rem; margin: 0 0 .6rem; padding: 0;}
.hero p {color: #DCE8F0; font-size: 1.08rem; max-width: 46rem; margin: 0;}
.card {background: #F1F6F9; color: #123047; border-radius: 10px; padding: 1.1rem 1.25rem; height: 100%; border-left: 5px solid #1F7A8C;}
.card.problem {border-left-color: #C8553D;}
.card b {display: block; font-size: 1.05rem; margin-bottom: .35rem;}
.flow {display: flex; flex-wrap: wrap; gap: .6rem; margin: .5rem 0 1rem;}
.step {flex: 1 1 190px; background: #F1F6F9; color: #123047; border-radius: 10px; padding: 1rem; border-top: 5px solid #1F7A8C;}
.step b {display: block; margin-bottom: .3rem;}
.hero {display: flex; align-items: center; justify-content: space-between; gap: 1.5rem; flex-wrap: wrap;}
.hero > div {flex: 1 1 320px;}
.say {display: flex; align-items: center; gap: 1rem; margin: .5rem 0 1rem;}
.bubble {background: #FFF3DC; color: #123047; border-radius: 16px 16px 16px 4px; padding: .9rem 1.2rem; font-weight: 600;}
.icon {font-size: 2.4rem; line-height: 1.2;}
.stTabs [data-baseweb="tab"] p {font-size: 1.05rem; font-weight: 600;}
</style>
""",
    unsafe_allow_html=True,
)


def mascot(mood="hello", width=150):
    """Cartoon invoice drawn in code, so no image files are needed."""
    colour, mouth = {
        "hello": ("#1F7A8C", "M45 74 Q60 88 75 74"),
        "happy": ("#2E8B57", "M42 72 Q60 96 78 72 Z"),
        "worried": ("#C8553D", "M45 84 Q60 70 75 84"),
    }[mood]
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 140">
<path d="M18 8H102V130L88 120L74 130L60 120L46 130L32 120L18 130Z" fill="#fff" stroke="{colour}" stroke-width="5" stroke-linejoin="round"/>
<rect x="32" y="22" width="56" height="9" rx="4" fill="{colour}"/>
<circle cx="46" cy="55" r="6" fill="#123047"/><circle cx="74" cy="55" r="6" fill="#123047"/>
<path d="{mouth}" fill="none" stroke="#123047" stroke-width="5" stroke-linecap="round"/>
<circle cx="34" cy="70" r="6" fill="#F2A93B" opacity=".6"/><circle cx="86" cy="70" r="6" fill="#F2A93B" opacity=".6"/>
<path d="M36 104H84" stroke="{colour}" stroke-width="5" stroke-linecap="round"/>
</svg>"""
    data = base64.b64encode(svg.encode()).decode()
    return f'<img src="data:image/svg+xml;base64,{data}" width="{width}" alt="Invoice mascot looking {mood}">'


def say(mood, message):
    st.markdown(
        f'<div class="say">{mascot(mood, 90)}<div class="bubble">{message}</div></div>',
        unsafe_allow_html=True,
    )


def card(title, text, kind=""):
    st.markdown(
        f'<div class="card {kind}"><b>{title}</b>{text}</div>',
        unsafe_allow_html=True,
    )


st.markdown(
    f"""
<div class="hero">
<div>
<h1>📦 Vendor Invoice Intelligence Portal</h1>
<p>When a supplier sends a bill, this tool helps your finance team answer two questions: what should shipping cost, and does this bill need a person to check it?</p>
</div>
{mascot()}
</div>
""",
    unsafe_allow_html=True,
)
st.write("")

home, freight_tab, flag_tab = st.tabs(
    ["👋 Start here", "🚚 Estimate shipping cost", "🔎 Check an invoice"]
)

# --------------------------------------------------
# Start here
# --------------------------------------------------
with home:
    st.subheader("The problem")
    c1, c2, c3 = st.columns(3)
    with c1:
        card("Shipping costs are hard to plan", "Without an estimate, it is difficult to set budgets or question a vendor's freight charge.", "problem")
    with c2:
        card("Checking every bill is slow", "Reviewing invoices by hand takes time that could go to the ones that matter.", "problem")
    with c3:
        card("Unusual bills can slip through", "A mismatched or abnormal invoice may get paid before anyone notices.", "problem")

    st.subheader("How it works")
    st.markdown(
        """
<div class="flow">
<div class="step"><div class="icon">📨</div><b>1. A vendor sends an invoice</b>A bill listing how many units were supplied and what they cost.</div>
<div class="step"><div class="icon">⌨️</div><b>2. You type in its numbers</b>Pick a tab above and copy the figures from the invoice.</div>
<div class="step"><div class="icon">🧠</div><b>3. A trained model reads them</b>It applies patterns learned from earlier data.</div>
<div class="step"><div class="icon">✅</div><b>4. You get an answer</b>A shipping cost estimate, or a review recommendation.</div>
</div>
""",
        unsafe_allow_html=True,
    )

    st.subheader("Which tool do I need?")
    c1, c2 = st.columns(2)
    with c1:
        card("🚚 Estimate shipping cost", "You know the quantity and invoice amount, and want to know the likely freight charge (the cost of transporting the goods).")
    with c2:
        card("🔎 Check an invoice", "You have the full invoice details, and want to know if someone should approve it manually.")

    st.write("")
    st.info("The results are predictions to support your decision. They can be wrong, so use your own judgement for large or unusual payments.")

    with st.expander("What do these words mean?"):
        st.markdown(
            """
- **Vendor:** a company that supplies goods to you.
- **Invoice:** the bill the vendor sends.
- **Freight:** the charge for shipping the goods.
- **Flagged:** marked for a person to review before payment.
"""
        )

# --------------------------------------------------
# Freight estimate
# --------------------------------------------------
with freight_tab:
    st.subheader("Estimate the shipping cost")
    say("hello", "Give me the quantity and invoice amount, and I'll estimate the shipping.")
    st.write("Enter two numbers from the invoice. The example values are there so you can try it straight away.")

    with st.form("freight_form"):
        col1, col2 = st.columns(2)
        with col1:
            quantity = st.number_input(
                "Quantity (units)", min_value=1, value=1200,
                help="How many units the invoice covers.",
            )
        with col2:
            dollars = st.number_input(
                "Invoice amount (USD)", min_value=1.0, value=18500.0,
                help="Total value of the invoice in US dollars.",
            )
        submit_freight = st.form_submit_button("Estimate shipping cost", type="primary")

    if submit_freight:
        try:
            with st.spinner("Estimating..."):
                prediction = predict_freight_cost(
                    {"Quantity": [quantity], "Dollars": [dollars]}
                )["Predicted_Freight"]
            estimate = float(prediction[0])
        except Exception as error:
            st.error("The estimate could not be calculated. Check that the freight model file is available.")
            st.exception(error)
        else:
            say("happy", "Done! Here is your shipping estimate. 🚚")
            with st.container(border=True):
                m1, m2, m3 = st.columns(3)
                m1.metric("Estimated shipping cost", f"${estimate:,.2f}")
                m2.metric("Share of invoice amount", f"{estimate / dollars:.2%}")
                m3.metric("Shipping per unit", f"${estimate / quantity:,.3f}")
                st.caption("Compare this with the vendor's freight charge. A large gap is worth asking about.")

# --------------------------------------------------
# Invoice check
# --------------------------------------------------
with flag_tab:
    st.subheader("Does this invoice need manual approval?")
    say("hello", "Show me the invoice figures and I'll run the check.")
    st.write("Fill in both groups, then run the check.")

    with st.form("invoice_flag_form"):
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**What the invoice says**")
            invoice_quantity = st.number_input("Units billed", min_value=1, value=50)
            invoice_dollars = st.number_input("Amount billed (USD)", min_value=1.0, value=352.95)
            freight = st.number_input("Shipping charge (USD)", min_value=0.0, value=1.73)
        with col2:
            st.markdown("**Item records linked to it**")
            total_item_quantity = st.number_input(
                "Total item units", min_value=1, value=162,
                help="Units added up across the related item lines.",
            )
            total_item_dollars = st.number_input(
                "Total item value (USD)", min_value=1.0, value=2476.0,
                help="Value added up across the related item lines.",
            )
        submit_flag = st.form_submit_button("Check invoice", type="primary")

    if submit_flag:
        try:
            with st.spinner("Checking..."):
                flag_prediction = predict_invoice_flag(
                    {
                        "invoice_quantity": [invoice_quantity],
                        "invoice_dollars": [invoice_dollars],
                        "Freight": [freight],
                        "total_item_quantity": [total_item_quantity],
                        "total_item_dollars": [total_item_dollars],
                    }
                )["Predicted_Flag"]
            is_flagged = bool(flag_prediction[0])
        except Exception as error:
            st.error("The check could not run. Check that the invoice model file is available.")
            st.exception(error)
        else:
            if is_flagged:
                say("worried", "Hold on. A person should look at this one. 🔎")
                st.error("**Manual approval needed.** Ask a team member to verify this invoice before paying.")
            else:
                say("happy", "No review flag on this one. 👍")
                st.success("**Not flagged.** The model suggests this invoice can be auto-approved.")

            with st.container(border=True):
                st.markdown("**Quick comparison**")
                m1, m2, m3 = st.columns(3)
                m1.metric("Units: billed minus item records", f"{invoice_quantity - total_item_quantity:+,}")
                m2.metric("USD: billed minus item records", f"{invoice_dollars - total_item_dollars:+,.2f}")
                m3.metric("Shipping as share of bill", f"{freight / invoice_dollars:.2%}")
                st.caption("These are simple calculations to help your review. They are not the model's explanation of its decision.")