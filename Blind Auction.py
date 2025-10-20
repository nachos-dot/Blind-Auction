import streamlit as st

# ---------------- LOGO ----------------
logo = r'''
                         ___________
                         \         /
                          )_______(
                          |"""""""|_.-._,.---------.,_.-._
                          |       | | |               | | ''-.
                          |       |_| |_             _| |_..-'
                          |_______| '-' `'---------'` '-'
                          )"""""""(
                         /_________\\
                       .-------------.
                      /_______________\\
'''
st.code(logo, language="")

# ---------------- SIDEBAR / ADMIN ----------------
st.sidebar.header("Settings")
# Admin toggle to reveal bids (OFF by default to keep auction blind)
reveal_bids_admin = st.sidebar.checkbox("Reveal bids (admin)", value=False)
# Optional debug info
debug_show_winner_immediately = st.sidebar.checkbox("Show winner immediately (debug)", value=False)
st.sidebar.caption("This is a blind auction. Bids are hidden by default.")

# ---------------- SESSION STATE ----------------
if "bids" not in st.session_state:
    # store as list of dicts to allow multiple bids with same name
    st.session_state.bids = []  # each item: {"name": str, "price": int}
if "auction_finished" not in st.session_state:
    st.session_state.auction_finished = False
if "message" not in st.session_state:
    st.session_state.message = ""

# ---------------- HELPERS ----------------
def find_highest_bidder_list(bids_list):
    """Return (winner_name, highest_price) or (None, None) if no bids."""
    if not bids_list:
        return None, None
    best = max(bids_list, key=lambda x: x["price"])
    return best["name"], best["price"]

# ---------------- AUCTION FORM ----------------
st.markdown("### Place your bid")

with st.form("bid_form"):
    name = st.text_input("What is your name?", key="name_input")
    price = st.number_input("What is your bid? $", min_value=0, step=1, value=0, key="price_input")
    continue_choice = st.selectbox("Are there any other bidders?", ["yes", "no"], key="continue_choice_input")
    submit = st.form_submit_button("Submit Bid")

if submit and not st.session_state.auction_finished:
    try:
        name_clean = str(name).strip()
        if not name_clean:
            st.warning("Please enter your name.")
        else:
            price_val = int(price)
            st.session_state.bids.append({"name": name_clean, "price": price_val})
            st.session_state.message = f"Bid recorded: {name_clean} -> ${price_val}"

            if continue_choice == "no":
                st.session_state.auction_finished = True
    except Exception as e:
        st.error(f"An error occurred while recording the bid: {e}")

# ---------------- BLIND AUCTION DISPLAY ----------------
# Show only the number of bids received to participants
num_bids = len(st.session_state.bids)
st.markdown(f"**Number of bids received:** {num_bids}")

# If admin wants to inspect, allow revealing the full bid table
if reveal_bids_admin:
    st.markdown("### (Admin) Revealed Bids")
    try:
        import pandas as pd
        df = pd.DataFrame(st.session_state.bids)
        st.table(df)
    except Exception:
        for entry in st.session_state.bids:
            st.write(f"{entry['name']} : ${entry['price']}")

# ---------------- WINNER (shown after auction finishes) ----------------
# If debug_show_winner_immediately is on, show winner regardless (for debugging)
if st.session_state.auction_finished or debug_show_winner_immediately:
    winner, highest_bid = find_highest_bidder_list(st.session_state.bids)
    if winner is None:
        st.info("No bids were placed.")
    else:
        st.success(f"🎉 The winner is **{winner}** with a bid of **${highest_bid}**")

# ---------------- LAST MESSAGE ----------------
if st.session_state.message:
    st.info(st.session_state.message)

# ---------------- RESTART ----------------
if st.button("Restart Auction"):
    st.session_state.bids = []
    st.session_state.auction_finished = False
    st.session_state.message = ""
    # clear form widget values
    st.session_state["name_input"] = ""
    st.session_state["price_input"] = 0
    st.session_state["continue_choice_input"] = "yes"
    st.experimental_rerun()
