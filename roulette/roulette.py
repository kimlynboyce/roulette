import streamlit as st
import random
import time
from datetime import datetime, timedelta
import sqlite3

# Database setup
conn = sqlite3.connect('bank.db', check_same_thread=False)
c = conn.cursor()
c.execute('CREATE TABLE IF NOT EXISTS user (balance REAL, last_topup TEXT)')
conn.commit()

def get_data():
    c.execute('SELECT balance, last_topup FROM user')
    data = c.fetchone()
    if not data:
        c.execute('INSERT INTO user VALUES (10000.0, ?)', (datetime.now().isoformat(),))
        conn.commit()
        return 10000.0, datetime.now().isoformat()
    return data

balance, last_topup = get_data()
last_date = datetime.fromisoformat(last_topup)
can_topup = datetime.now() > last_date + timedelta(days=1)

st.title("Mobile Roulette")
st.metric("Balance", f"${balance:,.2f}")

# Top-up logic
if balance <= 0:
    if can_topup:
        if st.button("Reset Daily 10k"):
            c.execute('UPDATE user SET balance = 10000.0, last_topup = ?', (datetime.now().isoformat(),))
            conn.commit()
            st.rerun()
    else:
        wait_time = (last_date + timedelta(days=1)) - datetime.now()
        st.error(f"Bankrupt. Next top-up available in: {str(wait_time).split('.')[0]}")

# Betting UI
bet_amount = st.number_input("Bet Amount", min_value=0.0, max_value=balance, step=100.0)
bet_type = st.selectbox("Bet On", ["Red", "Black", "Number (0-36)"])
target_number = None

if bet_type == "Number (0-36)":
    target_number = st.number_input("Select Number", min_value=0, max_value=36)

if st.button("SPIN") and balance > 0 and bet_amount > 0:
    result = random.randint(0, 36)
    reds = [1, 3, 5, 7, 9, 12, 14, 16, 18, 19, 21, 23, 25, 27, 30, 32, 34, 36]
    color = "Red" if result in reds else "Black" if result != 0 else "Green"
    
    st.header(f"Result: {result} ({color})")
    
    win = False
    if bet_type == "Red" and color == "Red": win = True
    elif bet_type == "Black" and color == "Black": win = True
    elif bet_type == "Number (0-36)" and result == target_number:
        win = True
        bet_amount *= 35 # Higher payout for numbers

    new_balance = balance + bet_amount if win else balance - bet_amount
    c.execute('UPDATE user SET balance = ?', (new_balance,))
    conn.commit()
    
    if win: st.success(f"Winner! +${bet_amount}")
    else: st.error(f"Lost -${bet_amount}")
    time.sleep(1)
    st.rerun()