import streamlit as st
import json
import os

# -------------------- Configurazione Pagina --------------------
st.set_page_config(page_title="Gestionale Officina", layout="wide")

file_dati = "dati.json"

# Caricamento dati
if os.path.exists(file_dati):
    with open(file_dati, "r") as f:
        st.session_state.dati_reparti = json.load(f)
else:
    if 'dati_reparti' not in st.session_state:
        st.session_state.dati_reparti = {}

def salva_su_file():
    with open(file_dati, "w") as f:
        json.dump(st.session_state.dati_reparti, f, indent=4)

# -------------------- Login --------------------
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False

if not st.session_state.logged_in:
    st.title("Login Gestionale Officina")
    user = st.text_input("Nome utente")
    pw = st.text_input("Password", type="password")
    if st.button("Accedi"):
        if user == "admin" and pw == "1234":
            st.session_state.logged_in = True
            st.rerun()
        else:
            st.error("Credenziali errate")
    st.stop()

# -------------------- Menu Principale --------------------
st.sidebar.title(f"Officina 🛠️")
scelta = st.sidebar.radio("Vai a:", ["Produzione", "Nuovo Inserimento"])

reparti_lista = ["Ordini", "Robot", "Linee", "Schlatter 1", "Schlatter 2",
                 "Laser tubo", "Presse", "Piegafilo", "Raddrizzatrici", "Laser lamiera", "Piegatubi"]

# -------------------- Logica Produzione --------------------
if scelta == "Produzione":
    st.header("Tabellone Produzione")
    
    reparto_sel = st.selectbox("Seleziona Reparto", reparti_lista)
    
    chiave_reparto = reparto_sel
    if reparto_sel == "Robot":
        robot_num = st.select_slider("Seleziona Robot", options=[f"ROBOT {i}" for i in range(1, 18)])
        chiave_reparto = f"Robot_{robot_num}"

    if chiave_reparto not in st.session_state.dati_reparti:
        st.session_state.dati_reparti[chiave_reparto] = []

    # Visualizzazione Tabella Modificabile
    dati = st.session_state.dati_reparti[chiave_reparto]
    
    if dati:
        # Usiamo l'editor di tabelle di Streamlit (molto potente su mobile)
        edited_df = st.data_editor(dati, column_config={
            "0": "ID", "1": "Descrizione", "2": "Quantità", "3": "Note"
        }, num_rows="dynamic", key=f"editor_{chiave_reparto}")
        
        if st.button("Salva Modifiche"):
            st.session_state.dati_reparti[chiave_reparto] = edited_df
            salva_su_file()
            st.success("Dati aggiornati!")
    else:
        st.info("Nessun dato presente.")
        if st.button("Aggiungi riga vuota"):
            st.session_state.dati_reparti[chiave_reparto].append(["", "", "", ""])
            salva_su_file()
            st.rerun()

# -------------------- Nuovo Inserimento --------------------
elif scelta == "Nuovo Inserimento":
    st.header("Nuovo Inserimento Rapido")
    
    with st.form("form_inserimento"):
        rep = st.selectbox("Reparto", reparti_lista)
        rob = ""
        if rep == "Robot":
            rob = st.selectbox("Specifica Robot", [f"ROBOT {i}" for i in range(1, 18)])
        
        c1, c2 = st.columns(2)
        id_val = c1.text_input("ID")
        qty_val = c2.text_input("Quantità")
        desc_val = st.text_input("Descrizione")
        note_val = st.text_area("Note")
        
        if st.form_submit_button("Invia in Produzione"):
            key = f"{rep}_{rob}" if rep == "Robot" else rep
            if key not in st.session_state.dati_reparti:
                st.session_state.dati_reparti[key] = []
            
            st.session_state.dati_reparti[key].append([id_val, desc_val, qty_val, note_val])
            salva_su_file()
            st.success(f"Inserito con successo in {key}!")

if st.sidebar.button("Esci"):
    st.session_state.logged_in = False
    st.rerun()