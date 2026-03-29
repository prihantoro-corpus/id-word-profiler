import streamlit as st
import pandas as pd
import re
import altair as alt
from collections import Counter

import pypdf
import io

# --- Constants & Configuration ---
# File paths (relative to the current directory)
TYPE_WORDLIST_PATH = "tbik_wordlist_type.csv"
LEMMA_WORDLIST_PATH = "tbik_wordlist_lemma.csv"
LEXICON_PATH = "tokeniser lemmatiser tagger/lexicon.txt"

# Clitic constants from user's files
PRONOMINAL_SE = {"semua", "segala", "sesuatu", "seseorang", "sebagian", "sejumlah", "sekelompok"}
BLOCK_KU_PREFIX = {"kuliah", "kuning", "kurang"}
BLOCK_KU_MU_SUFFIX = {"aku", "kamu", "ilmu", "tamu"}

# --- Data Loading & Parsing Functions ---

@st.cache_data
def load_wordlist(path, category_col):
    """Loads the CSV wordlist and returns a mapping from word/lemma to Level."""
    try:
        df = pd.read_csv(path)
        mapping = dict(zip(df[category_col].astype(str).str.lower(), df["Level"]))
        return mapping
    except Exception as e:
        st.error(f"Error loading {path}: {e}")
        return {}

def extract_text_from_pdf(uploaded_file):
    """Extracts text from an uploaded PDF file."""
    try:
        reader = pypdf.PdfReader(uploaded_file)
        text = ""
        for page in reader.pages:
            content = page.extract_text()
            if content:
                text += content + "\n"
        return text
    except Exception as e:
        st.error(f"Error extracting PDF text: {e}")
        return ""

def safe_decode(bytes_content):
    """Try various encodings to decode bytes content."""
    for enc in ["utf-8", "latin-1", "cp1252"]:
        try:
            return bytes_content.decode(enc)
        except UnicodeDecodeError:
            continue
    return bytes_content.decode("utf-8", errors="ignore")

def parse_custom_wordlist(uploaded_file):
    """Parses a custom wordlist file and returns a mapping {word: category}."""
    mapping = {}
    try:
        filename = uploaded_file.name.lower()
        if filename.endswith(".csv"):
            df = pd.read_csv(uploaded_file)
        elif filename.endswith(".xlsx"):
            df = pd.read_excel(uploaded_file)
        elif filename.endswith(".txt"):
            content = safe_decode(uploaded_file.read())
            lines = [line.strip() for line in content.split("\n") if line.strip()]
            if lines and "\t" in lines[0]:
                rows = [l.split("\t") for l in lines]
                df = pd.DataFrame(rows, columns=["Word", "Category"])
            else:
                df = pd.DataFrame(lines, columns=["Word"])
        else:
            return None

        cols = list(df.columns)
        if len(cols) >= 2:
            mapping = dict(zip(df[cols[0]].astype(str).str.lower(), df[cols[1]]))
        elif len(cols) == 1:
            mapping = {word.lower(): "Covered" for word in df[cols[0]].astype(str)}
        return mapping
    except Exception as e:
        st.error(f"Error parsing custom wordlist {uploaded_file.name}: {e}")
        return None

@st.cache_data
def load_lexicon(path):
    """Loads the lexicon.txt and returns a map from word to lemma."""
    lemma_map = {}
    try:
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                parts = line.strip().split("\t")
                if len(parts) >= 3:
                    word, lemma = parts[0].lower(), parts[2].lower()
                    if word not in lemma_map:
                        lemma_map[word] = lemma
    except Exception as e:
        st.error(f"Error loading lexicon: {e}")
    return lemma_map

# --- Tokenization Logic ---

def tokenize_clitics(word):
    """Splits Indonesian clitics (ku-, -nya, -ku, -mu)."""
    prefix_tokens = []
    suffix_tokens = []
    W = word.lower()
    if len(W) <= 3: return [W]
    if W.startswith("ku"):
        remainder = W[2:]
        if len(remainder) >= 4 and W not in BLOCK_KU_PREFIX:
            prefix_tokens.append("ku"); W = remainder
    if W.endswith("nya") and len(W) > 5:
        if W.startswith("se"):
            base = W[:-3]
            if base in PRONOMINAL_SE: W = base; suffix_tokens.insert(0, "nya")
        else: W = W[:-3]; suffix_tokens.insert(0, "nya")
    if W.endswith("ku") or W.endswith("mu"):
        suffix = W[-2:]; base = W[:-2]
        if len(base) >= 4 and W not in BLOCK_KU_MU_SUFFIX:
            W = base; suffix_tokens.insert(0, suffix)
    return prefix_tokens + [W] + suffix_tokens

def process_token(token, lemma_map, use_lemma=True):
    """Processes a single token based on the selected mode logic."""
    if not use_lemma: return [token.lower()]
    t_lower = token.lower()
    if t_lower in lemma_map: return [lemma_map[t_lower]]
    parts = tokenize_clitics(t_lower)
    return [lemma_map.get(part, part) for part in parts]

# --- Sample Texts for Demo ---
SAMPLE_TEXTS = {
    "None": "",
    "Berita Ekonomi (Formal)": """Pemerintah Indonesia terus berupaya meningkatkan pertumbuhan ekonomi melalui berbagai kebijakan fiskal dan moneter. Dalam laporan terbaru, Menteri Keuangan menyatakan bahwa investasi asing langsung ke Indonesia mengalami kenaikan yang signifikan pada kuartal pertama tahun ini. Sektor teknologi dan infrastruktur menjadi penyumbang terbesar dalam pencapaian tersebut. Namun, tantangan global seperti inflasi dan ketidakpastian rantai pasok tetap harus diwaspadai agar stabilitas dalam negeri tetap terjaga.""",
    "Cerita Pendek (Narrative)": """Di sebuah desa kecil di kaki gunung, hiduplah seorang anak laki-laki bernama Budi. Setiap pagi, ia berjalan kaki menuju sekolahnya yang terletak cukup jauh. Buku-buku tua selalu menemaninya di dalam tas ranselnya yang sudah mulai pudar warnanya. Meskipun lelah, rasa ingin tahu yang besar mengalahkan segalanya. Ia ingin menjadi guru suatu hari nanti, agar bisa membagi ilmu kepada anak-anak lain di desanya. Suara burung berkicau dan udara pagi yang segar selalu memberinya semangat baru setiap hari.""",
    "Opini Budaya (Casual)": """Budaya gotong royong adalah jati diri bangsa Indonesia yang harus selalu kita rawat bersama. Di era digital seperti sekarang, tantangannya memang makin berat karena sifat individualisme yang mulai muncul di tengah masyarakat kota besar. Namun, kalau kita lihat lagi ke lingkungan sekitar, praktik saling bantu ini sebenarnya masih sangat kuat, terutama dalam momen-momen sulit. Kita butuh cara-cara kreatif untuk membangkitkan kembali semangat ini, misalnya melalui kolaborasi di media sosial atau kegiatan komunitas kreatif lokal.""",
    "Akuntansi (Specialized)": """Neraca saldo harus mencerminkan posisi keuangan yang akurat setelah proses penyesuaian jurnal penutup. Auditor akan mengecek akun amortisasi dan depresiasi aset tetap untuk memastikan kepatuhan terhadap standar pelaporan keuangan. Setiap transaksi debit dan kredit harus dicatat dalam buku besar pembantu untuk menghindari selisih material pada laporan arus kas perusahaan.""",
    "Kimia (Specialized)": """Senyawa hidrokarbon mengalami reaksi pembakaran sempurna yang menghasilkan karbon dioksida dan uap air. Dalam eksperimen ini, kita menggunakan pereaksi kimia untuk mengamati laju reaksi berdasarkan prinsip entalpi dan entropi. Konsentrasi larutan dihitung menggunakan metode stoikiometri untuk menentukan hasil teoritis dari presipitasi kalsium karbonat dalam tabung reaksi."""
}

# --- Main App ---

def main():
    st.set_page_config(page_title="Indonesian Word Profiler", layout="wide")
    st.title("🇮🇩 Indonesian Word Profiler")
    st.markdown("Analyze vocabulary profile using TBIK levels or your own custom wordlists.")
    
    st.sidebar.header("Settings")
    mode = st.sidebar.radio("Analysis Mode", ["Word Mode", "Lemma Mode"])
    use_lemma_mode = (mode == "Lemma Mode")
    
    st.sidebar.subheader("1. Text Inputs")
    available_samples = [k for k in SAMPLE_TEXTS.keys() if k != "None"]
    sample_choices = st.sidebar.multiselect("Select built-in demo texts:", available_samples)
    uploaded_files = st.sidebar.file_uploader("Upload text or PDF files", type=["txt", "pdf"], accept_multiple_files=True)
    direct_text = st.sidebar.text_area("Paste text here (Max 1000 words):", height=150)
    
    st.sidebar.subheader("2. Custom Wordlists")
    custom_wl_files = st.sidebar.file_uploader("Upload custom wordlists (CSV/XLSX/TXT):", type=["csv", "xlsx", "txt"], accept_multiple_files=True)
    
    lexicon = load_lexicon(LEXICON_PATH) if use_lemma_mode else {}
    if use_lemma_mode:
        profile_map = load_wordlist(LEMMA_WORDLIST_PATH, "Lemma")
    else:
        profile_map = load_wordlist(TYPE_WORDLIST_PATH, "Word")
    
    all_inputs = {}
    for choice in sample_choices: all_inputs[f"Built-in: {choice}"] = SAMPLE_TEXTS[choice]
    
    for f in uploaded_files:
        if f.name.lower().endswith(".pdf"):
            all_inputs[f"PDF: {f.name}"] = extract_text_from_pdf(f)
        else:
            all_inputs[f"File: {f.name}"] = safe_decode(f.read())
            
    if direct_text.strip():
        words = direct_text.split()
        if len(words) > 1000:
            st.sidebar.warning(f"⚠️ Truncated to 1000 words.")
            direct_text = " ".join(words[:1000])
        all_inputs["Direct Input"] = direct_text

    custom_wordlists = {}
    for cl_file in custom_wl_files:
        mapping = parse_custom_wordlist(cl_file)
        if mapping: custom_wordlists[cl_file.name] = mapping

    if not all_inputs:
        st.info("Please provide some text to analyze via the sidebar.")

    run_pressed = st.sidebar.button("🚀 Run Word Profiler", use_container_width=True)

    if all_inputs and run_pressed:
        individual_tokens = {}
        global_tokens = []
        for name, text in all_inputs.items():
            raw_tokens = re.findall(r"\b\w+\b", text)
            processed = []
            for tok in raw_tokens: processed.extend(process_token(tok, lexicon, use_lemma_mode))
            individual_tokens[name] = processed
            global_tokens.extend(processed)
            
        st.title("Analysis Results")
        wl_names = ["TBIK (Primary)"] + list(custom_wordlists.keys())
        main_tabs = st.tabs(wl_names)
        
        with main_tabs[0]:
            st.header("TBIK Wordlist Analysis")
            show_profile(global_tokens, profile_map, individual_tokens, "TBIK Wordlist")

        for i, name in enumerate(custom_wordlists.keys()):
            with main_tabs[i+1]:
                st.header(f"Custom Wordlist: {name}")
                show_profile(global_tokens, custom_wordlists[name], individual_tokens, name)

def show_profile(global_tokens, wordlist_map, individual_tokens, wl_name):
    st.subheader("1. Global Analysis (All Texts Combined)")
    display_profiler_results(global_tokens, wordlist_map, "Global", wl_name)
    if len(individual_tokens) > 1:
        st.subheader("2. Individual Analysis")
        sub_tabs = st.tabs(list(individual_tokens.keys()))
        for i, (name, tokens) in enumerate(individual_tokens.items()):
            with sub_tabs[i]: display_profiler_results(tokens, wordlist_map, name, wl_name)

def display_profiler_results(tokens, profile_map, name, wl_name):
    if not tokens:
        st.warning(f"No tokens found for {name}"); return
    counts = Counter(tokens); total = len(tokens)
    cat_counts = Counter(); oov_counts = Counter()
    for tok, count in counts.items():
        cat = profile_map.get(tok)
        if cat is not None: cat_counts[cat] += count
        else: oov_counts[tok] += count
            
    all_cats = sorted(list(set(profile_map.values())))
    rows = []
    for cat in all_cats:
        freq = cat_counts.get(cat, 0); prop = (freq / total) if total > 0 else 0
        perc = prop * 100
        label = f"Level {cat}" if str(cat).isdigit() else str(cat)
        rows.append({"Category": label, "Frequency": freq, "Proportion": round(prop, 4), "Percentage (%)": round(perc, 2)})
    
    oov_f = sum(oov_counts.values()); oov_prop = (oov_f / total) if total > 0 else 0
    oov_perc = oov_prop * 100
    rows.append({"Category": "OOV", "Frequency": oov_f, "Proportion": round(oov_prop, 4), "Percentage (%)": round(oov_perc, 2)})
    df = pd.DataFrame(rows)
    
    col1, col2 = st.columns([1, 2])
    with col1:
        st.table(df); st.write(f"**Total Tokens:** {total}")
    with col2:
        chart = alt.Chart(df).mark_bar().encode(
            x=alt.X("Category:N", sort=None, title="Level/Category"),
            y="Frequency:Q",
            color=alt.condition(alt.datum.Category == "OOV", alt.value("#ff4b4b"), alt.value("#4b8bff")),
            tooltip=["Category", "Frequency", "Percentage (%)"]
        ).properties(height=300)
        st.altair_chart(chart, use_container_width=True)
        
    with st.expander(f"View OOV Words for {name} ({wl_name})"):
        if oov_counts:
            oov_df = pd.DataFrame(oov_counts.items(), columns=["Word", "Frequency"])
            oov_df["Proportion"] = round(oov_df["Frequency"] / total, 4)
            oov_df["Percentage (%)"] = round(oov_df["Frequency"] / total * 100, 2)
            oov_df = oov_df.sort_values(by="Frequency", ascending=False).head(100)
            st.dataframe(oov_df, use_container_width=True)
        else: st.write("No OOV words found.")

if __name__ == "__main__":
    main()
