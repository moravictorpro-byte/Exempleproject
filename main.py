from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from scripts.generer_exemple_excel import main as generate_example_workbook


APP_TITLE = "Démonstrateur d’analyse métabolomique"
APP_DESCRIPTION = (
    "Importez un fichier Excel, sélectionnez les colonnes à analyser et générez "
    "une visualisation interactive."
)
EXAMPLE_FILE = Path("data/exemple_metabolomique.xlsx")
GRAPH_TYPES = [
    "Courbe",
    "Nuage de points",
    "Histogramme",
    "Diagramme en barres",
    "Boîte à moustaches",
    "Violon",
    "Carte de chaleur",
]


st.set_page_config(page_title=APP_TITLE, layout="wide")


def numeric_columns(df: pd.DataFrame) -> list[str]:
    """Retourne les colonnes détectées comme numériques."""
    return df.select_dtypes(include="number").columns.tolist()


def option_index(options: list[str], preferred: str | None) -> int:
    if preferred and preferred in options:
        return options.index(preferred)
    return 0


def optional_option(options: list[str], label: str, preferred: str | None = None) -> str | None:
    values = ["Aucune"] + options
    selected = st.selectbox(label, values, index=option_index(values, preferred or "Aucune"))
    return None if selected == "Aucune" else selected


def load_workbook(uploaded_file) -> dict[str, pd.DataFrame] | None:
    """Lit le fichier Excel sans modifier le fichier importé par l'utilisateur."""
    try:
        return pd.read_excel(uploaded_file, sheet_name=None)
    except Exception as exc:  # Affichage lisible, sans interrompre toute l'application.
        st.error(f"Le fichier ne peut pas être lu : {exc}")
        return None


def create_figure(
    df: pd.DataFrame,
    graph_type: str,
    x_col: str | None,
    y_cols: list[str],
    color_col: str | None,
    facet_col: str | None,
):
    """Crée une figure Plotly Express adaptée au type de graphique choisi."""
    data = df.copy()
    numeric_cols = numeric_columns(data)

    if data.isna().any().any():
        st.warning("Certaines valeurs sont manquantes ; Plotly les ignore généralement dans les graphiques.")

    if graph_type == "Carte de chaleur":
        if len(y_cols) < 2:
            st.error("La carte de chaleur nécessite au moins deux colonnes numériques.")
            return None
        invalid = [col for col in y_cols if col not in numeric_cols]
        if invalid:
            st.error("La carte de chaleur accepte uniquement des colonnes numériques.")
            return None
        corr = data[y_cols].corr(numeric_only=True)
        return px.imshow(
            corr,
            text_auto=True,
            color_continuous_scale="RdBu_r",
            title=f"Carte de chaleur des corrélations : {', '.join(y_cols)}",
        )

    if graph_type == "Histogramme":
        hist_col = y_cols[0] if y_cols else x_col
        if hist_col not in numeric_cols:
            st.error("L'histogramme nécessite une colonne numérique.")
            return None
        return px.histogram(
            data,
            x=hist_col,
            color=color_col,
            facet_col=facet_col,
            title=f"Histogramme de {hist_col}",
        )

    if not x_col or not y_cols:
        st.error("Sélectionnez au moins une colonne X et une colonne Y pour ce graphique.")
        return None

    if graph_type in {"Nuage de points", "Courbe", "Diagramme en barres"}:
        invalid = [col for col in y_cols if col not in numeric_cols]
        if invalid:
            st.error("Les colonnes Y sélectionnées doivent être numériques pour ce graphique.")
            return None
        title = f"{graph_type} : {', '.join(y_cols)} selon {x_col}"
        common_args = dict(data_frame=data, x=x_col, y=y_cols, color=color_col, facet_col=facet_col, title=title)
        if graph_type == "Nuage de points":
            return px.scatter(**common_args)
        if graph_type == "Courbe":
            return px.line(**common_args, markers=True)
        return px.bar(**common_args, barmode="group")

    y_col = y_cols[0]
    if y_col not in numeric_cols:
        st.error("La colonne Y doit être numérique pour une boîte à moustaches ou un violon.")
        return None
    title = f"{graph_type} : {y_col} par {x_col}"
    if graph_type == "Boîte à moustaches":
        return px.box(data, x=x_col, y=y_col, color=color_col, facet_col=facet_col, points="all", title=title)
    if graph_type == "Violon":
        return px.violin(data, x=x_col, y=y_col, color=color_col, facet_col=facet_col, box=True, points="all", title=title)

    st.error("Type de graphique non reconnu.")
    return None


st.title(APP_TITLE)
st.write(APP_DESCRIPTION)

with st.sidebar:
    st.header("Importation")
    uploaded_file = st.file_uploader("Glissez-déposez un fichier Excel", type=["xlsx", "xls"])

    if not EXAMPLE_FILE.exists():
        # Le fichier Excel est généré localement depuis le CSV source versionné.
        generate_example_workbook()

    st.download_button(
        "Télécharger le fichier d'exemple",
        data=EXAMPLE_FILE.read_bytes(),
        file_name=EXAMPLE_FILE.name,
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )

if uploaded_file is None:
    st.info("Aucun fichier n'a encore été importé. Utilisez la barre latérale pour charger un fichier Excel.")
    st.stop()

workbook = load_workbook(uploaded_file)
if not workbook:
    st.stop()

sheet_names = list(workbook.keys())
with st.sidebar:
    selected_sheet = st.selectbox("Feuille à analyser", sheet_names)

df = workbook[selected_sheet].copy()
all_columns = df.columns.astype(str).tolist()
df.columns = all_columns
num_cols = numeric_columns(df)

st.subheader("Aperçu des données")
col1, col2, col3 = st.columns(3)
col1.metric("Fichier", uploaded_file.name)
col2.metric("Lignes", f"{len(df):,}".replace(",", " "))
col3.metric("Colonnes", len(df.columns))
st.dataframe(df.head(20), use_container_width=True)

if not num_cols:
    st.error("Aucune colonne numérique n'est disponible dans cette feuille.")
    st.stop()

with st.sidebar:
    st.header("Paramètres du graphique")
    graph_type = st.selectbox("Type de graphique", GRAPH_TYPES)

    default_x = "Temps_h" if "Temps_h" in all_columns else all_columns[0]
    default_y = "Lactate_mM" if "Lactate_mM" in num_cols else num_cols[0]
    default_color = "Groupe" if "Groupe" in all_columns else None

    if graph_type == "Histogramme":
        x_col = None
        y_cols = [st.selectbox("Colonne numérique", num_cols, index=option_index(num_cols, default_y))]
    elif graph_type == "Carte de chaleur":
        x_col = None
        default_heatmap = [col for col in num_cols if col in ["Lactate_mM", "Glucose_mM", "Citrate_uM", "Succinate_uM"]]
        y_cols = st.multiselect("Colonnes numériques", num_cols, default=default_heatmap or num_cols[: min(4, len(num_cols))])
    else:
        x_col = st.selectbox("Colonne pour l'axe X", all_columns, index=option_index(all_columns, default_x))
        y_cols = st.multiselect("Colonne(s) pour l'axe Y", num_cols, default=[default_y])

    color_col = optional_option(all_columns, "Colonne de groupe / couleur", default_color)
    facet_col = optional_option(all_columns, "Colonne pour séparer les graphiques")

figure = create_figure(df, graph_type, x_col, y_cols, color_col, facet_col)

st.subheader("Visualisation")
if figure is not None:
    st.plotly_chart(figure, use_container_width=True)
else:
    st.info("Aucun graphique n'est affiché avec les paramètres actuels.")
