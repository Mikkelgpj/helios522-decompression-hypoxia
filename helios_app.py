
import streamlit as st
import numpy as np
import matplotlib.pyplot as plt

st.set_page_config(page_title='Hypoxia Incident Playback', layout='wide')
st.title('🚨 Hypoxia Incident Playback')

st.markdown("""
For educational purposes — simulate a gradual decompression incident.
Inspired by analysis of Helios 522.
""")

# --- physiology model (standalone copy so the app runs on its own) ---
def atm_pressure_hPa(altitude_ft):
    h_m = altitude_ft * 0.3048
    if h_m < 11000:
        T0 = 288.15; L = 0.0065; P0 = 1013.25
        return P0 * (1 - L*h_m/T0)**(9.80665*0.028964/(8.31447*L))
    P11 = 226.32; T11 = 216.65
    return P11 * np.exp(-9.80665*0.028964*(h_m-11000)/(8.31447*T11))

def hill(P, P50=26.0, n=2.7):
    return P**n / (P50**n + P**n)

def spo2_at_altitude(altitude_ft, on_oxygen=False):
    FiO2 = 1.0 if on_oxygen else 0.21
    P_atm_mmHg = atm_pressure_hPa(altitude_ft) * 0.75006
    pao2 = FiO2 * (P_atm_mmHg - 47) - 40/0.8
    return hill(max(pao2, 0.0))

def cognitive_capacity(spo2, k=1.3):
    if spo2 >= 0.95:
        return 1.0
    return max(0.0, 1 - ((0.95 - spo2)/0.45)**k)

with st.sidebar:
    st.header('Scenario')
    cruise_alt = st.slider('Cruise altitude (ft)', 10000, 41000, 35000, step=1000)
    cabin_climb_rate = st.slider('Cabin climb rate (ft/min)', 100, 5000, 800, step=100)
    warning_alt = st.slider('Cabin altitude when warning activates (ft)', 8000, 14000, 10000)
    crew_response_time_s = st.slider('Crew response time after warning (s)', 0, 300, 60)
    masks_donned = st.checkbox('Crew successfully don masks', value=True)

# --- build the time series ---
t = np.linspace(0, 40, 800)                       # minutes
cabin = np.minimum(cruise_alt, cabin_climb_rate * t)

t_warn = warning_alt / cabin_climb_rate
t_action = t_warn + crew_response_time_s/60.0

on_o2 = (t >= t_action) & masks_donned
spo2 = np.array([spo2_at_altitude(c, bool(o)) for c, o in zip(cabin, on_o2)])
cog = np.array([cognitive_capacity(s) for s in spo2])

below = np.where(cog < 0.5)[0]
tuc_s = (t[below[0]] - t_warn) * 60 if len(below) else float('inf')

col1, col2, col3 = st.columns(3)

fig1, ax = plt.subplots()
ax.plot(t, cabin, color='#0B2A6B', lw=2)
ax.axhline(warning_alt, ls='--', color='#F6A800')
ax.axvline(t_warn, ls=':', color='#6E7B8B')
ax.set_xlabel('Time (min)'); ax.set_ylabel('Cabin altitude (ft)'); ax.set_title('Cabin altitude')
col1.pyplot(fig1)

fig2, ax = plt.subplots()
ax.plot(t, spo2*100, color='#E8741E', lw=2)
ax.axhline(60, ls='--', color='#1A1A1A', label='LOC threshold')
ax.axvline(t_action, ls=':', color='#3FA9F5', label='Masks / action')
ax.set_xlabel('Time (min)'); ax.set_ylabel('SpO2 (%)'); ax.set_ylim(0, 100); ax.legend()
ax.set_title('SpO2')
col2.pyplot(fig2)

fig3, ax = plt.subplots()
ax.plot(t, cog*100, color='#1C6DD0', lw=2)
ax.set_xlabel('Time (min)'); ax.set_ylabel('Cognitive capacity (%)'); ax.set_ylim(0, 100)
ax.set_title('Cognitive capacity')
col3.pyplot(fig3)

if tuc_s == float('inf'):
    tuc_label = 'No incapacitation'
    outcome = '✅ Survivable — crew stays functional'
elif masks_donned and crew_response_time_s < tuc_s:
    tuc_label = f'{tuc_s:.0f} seconds'
    outcome = '✅ Recovered in time'
else:
    tuc_label = f'{tuc_s:.0f} seconds'
    outcome = '❌ Incapacitation before recovery'

st.metric('Time of useful consciousness', tuc_label)
st.metric('Outcome', outcome)
