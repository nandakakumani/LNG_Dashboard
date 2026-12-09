import streamlit as st
import pandas as pd

from hashlib import sha256
from io import BytesIO


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(page_title="SEFE LNG Exposure Dashboard", layout="wide")

if st.button("Clear Cache"):
    st.cache_data.clear()
    st.rerun()

st.markdown(
    """
    <style>
    .block-container {padding-top: 1rem;}
    h1, h2, h3 {color: white;}
    </style>
    """,
    unsafe_allow_html=True,
)
st.title("SEFE LNG Exposure Dashboard")

uploaded_file = st.file_uploader("Upload Master Dashboard", type=["xlsx", "xlsm"])
if uploaded_file is None:
    st.info("Upload the Master Dashboard to generate the exposure table.")
    st.stop()


# ============================================================
# DISPLAY LABELS AND WORKBOOK COLUMNS
# ============================================================

MIN_IFRS_YEAR = 2028
MTM_COLUMN_INDEX = 3  # Excel column D, zero-based.
DNK_COLUMN_INDEX = 7  # Excel column H, zero-based.
PROSPECTIVE_COLUMN_INDEX = 14  # Excel column O, zero-based.

EXPOSURE_LABELS = {
    "CARGO": "LNG",
    "PHYSICAL": "Index",
    "FINANCIAL": "Financial",
}

# Add exact aliases from 'All cargo refs', column B, if needed.
REGAS_CONTRACTS = {
    "Dunkerque": {"DUNKERQUE", "DUNKERQUE REGAS", "REGAS DUNKERQUE"},
    "Mukran": {"MUKRAN", "MUKRAN REGAS", "REGAS MUKRAN"},
    "Hanseatic": {"HANSEATIC", "HANSEATIC REGAS", "REGAS HANSEATIC"},
}

REQUIRED_COLUMNS = [
    "FIRM", "TYPE", "CONTRACT", "CARGO#/TRADEID", "PRODUCT", "VOLUME",
    "EXPOSURE DATE", "IFRS YEAR",
]
YEAR_MISMATCH_COLUMNS = [
    "CARGO#/TRADEID", "TRADESNEW CONTRACT", "MATCHED CONTRACT", "TYPE",
    "PRODUCT", "EXPOSURE DATE", "EXPOSURE DATE YEAR", "IFRS YEAR", "VOLUME_TBTU",
]
UNMATCHED_COLUMNS = [
    "CARGO#/TRADEID", "TRADESNEW CONTRACT", "TYPE", "PRODUCT", "EXPOSURE DATE",
    "EXPOSURE DATE YEAR", "IFRS YEAR", "VOLUME_TBTU",
]
UNCLASSIFIED_COLUMNS = [
    "PRODUCT", "CARGO#/TRADEID", "MATCHED CONTRACT", "TYPE", "IFRS YEAR",
    "EXPOSURE DATE", "EXPOSURE DATE YEAR", "VOLUME_TBTU",
]


def display_exposure_types(frame):
    result = frame.copy()
    if "TYPE" in result.columns:
        result["TYPE"] = result["TYPE"].map(EXPOSURE_LABELS).fillna(result["TYPE"])
    return result


# ============================================================
# TEXT CLEANING
# ============================================================


def clean_text_series(series):
    return (
        series.fillna("")
        .astype(str)
        .str.strip()
        .str.upper()
        .str.replace(r"\s+", " ", regex=True)
    )


def clean_text(value):
    if pd.isna(value):
        return ""
    return " ".join(str(value).strip().upper().split())


# ============================================================
# WORKBOOK READING
# ============================================================


@st.cache_data(show_spinner=False)
def read_workbook(file_bytes):
    trades = pd.read_excel(
        BytesIO(file_bytes), sheet_name="TRADESNEW", header=6, engine="openpyxl",
    )
    if trades.shape[1] <= PROSPECTIVE_COLUMN_INDEX:
        raise ValueError("TRADESNEW does not contain column O for Prospective status.")

    mtm_status = trades.iloc[:, MTM_COLUMN_INDEX].copy()
    cargo_index = trades.iloc[:, DNK_COLUMN_INDEX].copy()
    prospective_status = trades.iloc[:, PROSPECTIVE_COLUMN_INDEX].copy()
    trades.columns = [str(column).strip() for column in trades.columns]
    trades = trades.loc[:, trades.columns.isin(REQUIRED_COLUMNS)].copy()
    trades["IS MTM"] = clean_text_series(mtm_status).eq("MTM")
    trades["IS DNK INDEX"] = clean_text_series(cargo_index).eq("DNK")
    trades["IS PROSPECTIVE"] = clean_text_series(prospective_status).eq("PROSPECTIVE")

    cargo_refs = pd.read_excel(
        BytesIO(file_bytes), sheet_name="All cargo refs", header=None, engine="openpyxl",
    )
    return trades, cargo_refs


# ============================================================
# CONTRACT REFERENCE MAPPING
# ============================================================


@st.cache_data(show_spinner=False)
def build_reference_mapping(cargo_refs):
    mapping_rows = []
    for _, row in cargo_refs.iterrows():
        if len(row) < 3 or pd.isna(row.iloc[1]):
            continue
        contract = str(row.iloc[1]).strip()
        if not contract or clean_text(contract) == "CONTRACT":
            continue

        references = row.iloc[2:].dropna().astype(str).str.strip()
        references = references.loc[references.ne("")]
        for reference in references:
            mapping_rows.append({
                "REFERENCE_KEY": clean_text(reference),
                "MATCHED CONTRACT": contract,
            })

    mapping = pd.DataFrame(mapping_rows)
    if mapping.empty:
        return {}
    mapping = mapping.drop_duplicates(subset="REFERENCE_KEY", keep="first")
    return dict(zip(mapping["REFERENCE_KEY"], mapping["MATCHED CONTRACT"]))


def match_contracts(reference_series, reference_dictionary):
    reference_keys = clean_text_series(reference_series)
    matched = reference_keys.map(reference_dictionary)
    candidate = reference_keys.copy()
    for _ in range(3):
        candidate = candidate.str.replace(r"-\d+$", "", regex=True)
        matched = matched.fillna(candidate.map(reference_dictionary))
    return matched


# ============================================================
# DATA PREPARATION
# ============================================================


@st.cache_data(show_spinner=False)
def prepare_data(trades, reference_dictionary):
    data = trades.copy()
    data["FIRM"] = clean_text_series(data["FIRM"])
    data["TYPE"] = clean_text_series(data["TYPE"])
    data["PRODUCT"] = data["PRODUCT"].fillna("").astype(str).str.strip()
    data["CARGO#/TRADEID"] = data["CARGO#/TRADEID"].fillna("").astype(str).str.strip()
    data["TRADESNEW CONTRACT"] = data["CONTRACT"].fillna("").astype(str).str.strip()
    data["VOLUME"] = pd.to_numeric(data["VOLUME"], errors="coerce")
    data["EXPOSURE DATE"] = pd.to_datetime(data["EXPOSURE DATE"], errors="coerce")
    data["IFRS YEAR"] = pd.to_numeric(data["IFRS YEAR"], errors="coerce")

    # FIRM status is still read but not used as a filter.
    data = data.loc[
        data["TYPE"].isin(EXPOSURE_LABELS)
        & data["VOLUME"].notna()
        & data["EXPOSURE DATE"].notna()
        & data["IFRS YEAR"].notna()
        & data["CARGO#/TRADEID"].ne("")
    ].copy()
    data["IFRS YEAR"] = data["IFRS YEAR"].astype(int)
    data["EXPOSURE DATE YEAR"] = data["EXPOSURE DATE"].dt.year.astype(int)
    data["YEAR MISMATCH"] = data["EXPOSURE DATE YEAR"].ne(data["IFRS YEAR"])
    data["VOLUME_TBTU"] = data["VOLUME"] / 1_000_000
    data["MATCHED CONTRACT"] = match_contracts(data["CARGO#/TRADEID"], reference_dictionary)
    return data


# ============================================================
# PRODUCT CLASSIFICATION
# ============================================================


def classify_products(product_series, exposure_type):
    product_keys = clean_text_series(product_series)
    section = pd.Series("Unclassified", index=product_series.index, dtype="object")

    if exposure_type == "CARGO":
        section.loc[product_keys.eq("NWE")] = "NWE"
        section.loc[product_keys.eq("MED")] = "MED"
        section.loc[product_keys.eq("INDIA")] = "India"
        section.loc[product_keys.eq("JKTC")] = "JKTC"
        section_order = ["NWE", "MED", "India", "JKTC"]
    else:
        hh_mask = (
            product_keys.eq("HH")
            | product_keys.str.startswith("HH ")
            | product_keys.str.startswith("HH_")
        )
        aeco_mask = product_keys.str.contains(r"(?<![A-Z0-9])AECO(?![A-Z0-9])", regex=True)
        section.loc[hh_mask | aeco_mask] = "USGAS"
        oil_mask = product_keys.str.contains(
            r"\bBFL\b|\bJCC\b|DATED BRENT|BRENT FUTURES|\bBRENT\b|\bDUBAI\b|\bDFL\b",
            regex=True, na=False,
        )
        section.loc[oil_mask] = "Oil"
        eugas_mask = product_keys.str.contains(
            r"\bTTF\b|\bTHE\b|\bPEG\b|\bNBP\b|\bZTP\b", regex=True, na=False,
        )
        section.loc[eugas_mask] = "EUGAS"
        jkm_mask = product_keys.str.contains(r"\bJKM\b", regex=True, na=False)
        section.loc[jkm_mask] = "JKM"
        section_order = ["USGAS", "Oil", "EUGAS", "JKM"]
    return section, section_order


def normalise_display_products(product_series, section_series):
    display_product = product_series.fillna("").astype(str).str.strip()
    display_product.loc[display_product.str.upper().eq("MED")] = "ATL"
    eugas_mask = section_series.eq("EUGAS")
    display_product.loc[eugas_mask] = (
        display_product.loc[eugas_mask]
        .str.extract(r"^([A-Za-z]+)", expand=False)
        .fillna(display_product.loc[eugas_mask])
        .str.upper()
    )
    return display_product


def tourmaline_contract_mask(rows):
    return clean_text_series(rows["MATCHED CONTRACT"]).str.contains(
        r"(?<![A-Z0-9])TOURMALINE(?![A-Z0-9])", regex=True,
    )


def tourmaline_aec_mask(rows):
    is_aec = clean_text_series(rows["PRODUCT"]).str.contains(
        r"(?<![A-Z0-9])AEC(?![A-Z0-9])", regex=True,
    )
    return tourmaline_contract_mask(rows) & is_aec


def tourmaline_physical_aeco_mask(rows):
    # MTM is the physical AECO marker for Tourmaline, not a global rule.
    # An explicit AEC product remains the basis even if D also says MTM.
    return (
        tourmaline_contract_mask(rows) & rows["IS MTM"]
        & rows["TYPE"].ne("CARGO") & ~tourmaline_aec_mask(rows)
    )


# ============================================================
# NUMBER FORMATTING AND EXPOSURE TABLE
# ============================================================


def format_number(value):
    if pd.isna(value) or abs(value) < 0.00001:
        return "-"
    if value < 0:
        return f"({abs(value):,.2f})"
    return f"{value:,.2f}"


def build_exposure_table(filtered_data, section_order, selected_year, selected_type):
    """Use IFRS years for allocation and actual exposure months for drill-down."""
    table_data = filtered_data.copy()
    if selected_year == "All Years":
        column_field = "IFRS YEAR"
        source_columns = sorted(table_data[column_field].unique().tolist())
        display_column_map = {year: str(year) for year in source_columns}
    else:
        table_data = table_data.loc[table_data["IFRS YEAR"].eq(int(selected_year))].copy()
        table_data["EXPOSURE MONTH"] = table_data["EXPOSURE DATE"].dt.to_period("M")
        column_field = "EXPOSURE MONTH"
        source_columns = sorted(table_data[column_field].unique().tolist())
        display_column_map = {month: month.strftime("%b-%y") for month in source_columns}

    detail = pd.pivot_table(
        table_data,
        index=["SECTION", "MATCHED CONTRACT", "DISPLAY PRODUCT"],
        columns=column_field,
        values="VOLUME_TBTU",
        aggfunc="sum",
        fill_value=0,
    )
    detail = detail.reindex(columns=source_columns, fill_value=0).reset_index()
    detail = detail.loc[detail["SECTION"].isin(section_order)]
    show_side_totals = selected_type in {"CARGO", "PHYSICAL"}
    contract_totals = {}
    if show_side_totals and source_columns:
        contract_totals = detail.groupby("MATCHED CONTRACT")[source_columns].sum().sum(axis=1).to_dict()
    seen_contracts = set()
    output_rows = []
    subtotal_row_indexes = []

    for section_name in section_order:
        section_data = detail.loc[detail["SECTION"].eq(section_name)].copy()
        if section_data.empty:
            continue
        section_data = section_data.sort_values(by=["MATCHED CONTRACT", "DISPLAY PRODUCT"])
        for _, row in section_data.iterrows():
            contract = row["MATCHED CONTRACT"]
            output_row = {
                "Section": section_name,
                "Contract": contract,
                "Product": row["DISPLAY PRODUCT"],
            }
            for source_column in source_columns:
                output_row[display_column_map[source_column]] = row[source_column]
            if show_side_totals:
                output_row["Row Total"] = sum(row[column] for column in source_columns)
                if contract not in seen_contracts:
                    output_row["Contract Total"] = contract_totals.get(contract, 0)
                    seen_contracts.add(contract)
            output_rows.append(output_row)

        subtotal_row = {"Section": section_name, "Contract": f"{section_name} TOTAL", "Product": ""}
        for source_column in source_columns:
            subtotal_row[display_column_map[source_column]] = section_data[source_column].sum()
        if show_side_totals:
            subtotal_row["Row Total"] = section_data[source_columns].sum().sum()
        subtotal_row_indexes.append(len(output_rows))
        output_rows.append(subtotal_row)

    # Use detail only: summing the rendered rows would count subtotals twice.
    if selected_type == "CARGO" and not detail.empty:
        grand_total = {"Section": "", "Contract": "ALL LNG TOTAL", "Product": ""}
        for source_column in source_columns:
            grand_total[display_column_map[source_column]] = detail[source_column].sum()
        grand_total["Row Total"] = detail[source_columns].sum().sum()
        subtotal_row_indexes.append(len(output_rows))
        output_rows.append(grand_total)

    value_columns = [display_column_map[column] for column in source_columns]
    if show_side_totals:
        value_columns += ["Row Total", "Contract Total"]
    output = pd.DataFrame(output_rows, columns=["Section", "Contract", "Product"] + value_columns)
    return output, value_columns, subtotal_row_indexes


def build_tourmaline_aec_breakdown(filtered_rows, selected_year):
    """Keep the physical trade, booked basis and financial legs distinct."""
    basis_rows = filtered_rows.loc[tourmaline_aec_mask(filtered_rows)].copy()
    physical_rows = filtered_rows.loc[tourmaline_physical_aeco_mask(filtered_rows)].copy()
    if basis_rows.empty and physical_rows.empty:
        return pd.DataFrame()

    def aggregate(rows):
        periods = rows["IFRS YEAR"] if selected_year == "All Years" else rows["EXPOSURE DATE"].dt.to_period("M")
        return rows.groupby(periods)["VOLUME_TBTU"].sum()

    basis = aggregate(basis_rows)
    physical = aggregate(physical_rows)
    breakdown = pd.DataFrame({
        "Exposure": ["AECO Physical (MTM)", "AEC basis (booked)", "AECO Financial (AEC leg)", "HH Financial (AEC leg)"],
    })
    for period in sorted(set(basis.index) | set(physical.index)):
        label = str(period) if selected_year == "All Years" else period.strftime("%b-%y")
        volume = basis.get(period, 0)
        breakdown[label] = [physical.get(period, 0), volume, volume, -volume]
    return breakdown


# ============================================================
# TABLE STYLING
# ============================================================


def style_table(numeric_df, display_df, subtotal_rows, value_columns):
    def apply_row_style(row):
        styles = []
        is_subtotal = row.name in subtotal_rows
        for column in display_df.columns:
            cell_style = "text-align: center; vertical-align: middle;"
            is_negative = (
                column in value_columns
                and pd.notna(numeric_df.loc[row.name, column])
                and numeric_df.loc[row.name, column] < 0
            )
            if is_subtotal:
                cell_style += (
                    "background-color: #1f2937; font-weight: bold; "
                    "border-top: 2px solid #64748b; border-bottom: 1px solid #64748b; "
                )
                cell_style += "color: #ff4b4b;" if is_negative else "color: white;"
            elif is_negative:
                cell_style += "color: #dc2626; font-weight: 600;"
            styles.append(cell_style)
        return styles

    return display_df.style.apply(apply_row_style, axis=1).set_table_styles([
        {"selector": "thead th", "props": [
            ("background-color", "#111827"), ("color", "#ffffff"),
            ("font-weight", "700"), ("text-align", "center"),
            ("vertical-align", "middle"), ("border-bottom", "2px solid #475569"),
            ("padding", "10px"),
        ]},
        {"selector": "tbody td", "props": [
            ("text-align", "center"), ("vertical-align", "middle"), ("padding", "8px"),
        ]},
        {"selector": "th.row_heading", "props": [("display", "none")]},
        {"selector": "th.blank", "props": [("display", "none")]},
    ])


# ============================================================
# LOAD AND VALIDATE WORKBOOK
# ============================================================

file_bytes = uploaded_file.getvalue()
try:
    with st.spinner("Loading workbook..."):
        trades, cargo_refs = read_workbook(file_bytes)
except Exception as error:
    st.error(f"Failed to read DB: {error}")
    st.stop()

missing_columns = [column for column in REQUIRED_COLUMNS if column not in trades.columns]
if missing_columns:
    st.error(f"Missing TRADESNEW columns: {missing_columns}")
    st.stop()

reference_dictionary = build_reference_mapping(cargo_refs)
if not reference_dictionary:
    st.error("No references could be read from the 'All cargo refs' worksheet.")
    st.stop()

with st.spinner("Cleaning data and matching references..."):
    data = prepare_data(trades, reference_dictionary)

data = data.loc[data["IFRS YEAR"].ge(MIN_IFRS_YEAR)].copy()


# ============================================================
# MAIN CONTROLS
# ============================================================

control1, control2 = st.columns([1.2, 1])
with control1:
    selected_type = st.radio(
        "Exposure Type", options=list(EXPOSURE_LABELS),
        format_func=EXPOSURE_LABELS.__getitem__, horizontal=True,
    )
selected_type_label = EXPOSURE_LABELS[selected_type]
available_years = sorted(data["IFRS YEAR"].unique().tolist())

with control2:
    selected_year = st.selectbox(
        "IFRS Year View", options=["All Years"] + available_years,
        help="The drill-down shows actual exposure months, including adjacent calendar years.",
    )
    include_regas = st.toggle(
        "Include regas (Dunkerque, Mukran, Hanseatic)", value=False, key="include_regas",
    )
    include_prospective = st.toggle(
        "Include prospective", value=False, key="include_prospective",
        help="Include rows marked Prospective in TRADESNEW column O.",
    )

search = st.text_input("Search contract, reference or product", placeholder="Enter search text")


# ============================================================
# YEAR MISMATCH CHECK
# ============================================================

mismatch_mask = data["YEAR MISMATCH"]
if not include_prospective:
    mismatch_mask = mismatch_mask & ~data["IS PROSPECTIVE"]
year_mismatches = data.loc[mismatch_mask].copy()
if not year_mismatches.empty:
    st.warning(
        f"{len(year_mismatches):,} exposure rows across "
        f"{year_mismatches['CARGO#/TRADEID'].nunique():,} unique references have an "
        "EXPOSURE DATE year that differs from IFRS YEAR. The exposure remains allocated "
        "to its IFRS YEAR, while the drill-down shows the actual exposure month and year."
    )
    with st.expander("View exposure year mismatches"):
        mismatch_display = year_mismatches[YEAR_MISMATCH_COLUMNS].sort_values(
            by=["IFRS YEAR", "EXPOSURE DATE", "CARGO#/TRADEID"]
        )
        st.dataframe(display_exposure_types(mismatch_display), use_container_width=True, hide_index=True)


# ============================================================
# FILTER BY TYPE, IFRS YEAR, PROSPECTIVE AND REGAS
# ============================================================

filtered_before_contracts = data.loc[data["TYPE"].eq(selected_type)].copy()
if selected_year != "All Years":
    filtered_before_contracts = filtered_before_contracts.loc[
        filtered_before_contracts["IFRS YEAR"].eq(int(selected_year))
    ].copy()
if not include_prospective:
    filtered_before_contracts = filtered_before_contracts.loc[
        ~filtered_before_contracts["IS PROSPECTIVE"]
    ].copy()

regas_lookup = {
    clean_text(alias): terminal
    for terminal, aliases in REGAS_CONTRACTS.items()
    for alias in aliases
}
contract_for_regas = filtered_before_contracts["MATCHED CONTRACT"].fillna(
    filtered_before_contracts["TRADESNEW CONTRACT"]
)
regas_terminal = clean_text_series(contract_for_regas).map(regas_lookup)
is_regas = regas_terminal.notna()
if is_regas.any():
    summary = ", ".join(f"{terminal}: {regas_terminal.eq(terminal).sum():,}" for terminal in REGAS_CONTRACTS)
    status = "available for selection" if include_regas else "excluded"
    st.caption(f"Regas rows {status} in this type/year: {summary}")
else:
    st.caption("No regas contracts recognised in this type/year.")
if not include_regas:
    filtered_before_contracts = filtered_before_contracts.loc[~is_regas].copy()


# ============================================================
# CLASSIFY AND NORMALISE PRODUCTS
# ============================================================

filtered_before_contracts["SECTION"], section_order = classify_products(
    filtered_before_contracts["PRODUCT"], selected_type,
)
filtered_before_contracts["DISPLAY PRODUCT"] = normalise_display_products(
    filtered_before_contracts["PRODUCT"], filtered_before_contracts["SECTION"],
)

if selected_type == "CARGO":
    dnk_mask = filtered_before_contracts["IS DNK INDEX"]
    filtered_before_contracts.loc[dnk_mask, "SECTION"] = "NWE"
    filtered_before_contracts.loc[dnk_mask, "DISPLAY PRODUCT"] = "DNK"
else:
    aeco_physical_mask = tourmaline_physical_aeco_mask(filtered_before_contracts)
    filtered_before_contracts.loc[aeco_physical_mask, "SECTION"] = "USGAS"
    filtered_before_contracts.loc[aeco_physical_mask, "DISPLAY PRODUCT"] = "AECO Physical"


# ============================================================
# CONTRACT OPTIONS AND SESSION STATE
# ============================================================

available_contracts = sorted(filtered_before_contracts["MATCHED CONTRACT"].dropna().unique().tolist())
contract_context = (selected_type, selected_year, uploaded_file.name, sha256(file_bytes).hexdigest())

if st.session_state.get("last_contract_context") != contract_context:
    contract_selection = available_contracts.copy()
    st.session_state["last_contract_context"] = contract_context
    st.session_state.pop("product_selection", None)
    st.session_state.pop("last_product_context", None)
else:
    previous_options = set(st.session_state.get("previous_contract_options", []))
    previous_selection = set(st.session_state.get("saved_contract_selection", []))
    contract_selection = [
        contract for contract in available_contracts
        if contract in previous_selection or contract not in previous_options
    ]

st.session_state["previous_contract_options"] = available_contracts.copy()
st.session_state["saved_contract_selection"] = contract_selection.copy()

if not available_contracts:
    st.warning(f"No contracts could be matched for this {selected_type_label} selection.")
    unmatched_selection = filtered_before_contracts.loc[filtered_before_contracts["MATCHED CONTRACT"].isna()]
    if not unmatched_selection.empty:
        with st.expander("View unmatched references"):
            st.dataframe(
                display_exposure_types(unmatched_selection[UNMATCHED_COLUMNS]),
                use_container_width=True, hide_index=True,
            )
    st.stop()


def save_contract_selection():
    st.session_state["saved_contract_selection"] = list(st.session_state["contract_selection"])


st.subheader("Contract Selection")
contract_button1, contract_button2, _ = st.columns([1, 1, 4])
with contract_button1:
    if st.button("Select all contracts", use_container_width=True):
        st.session_state["saved_contract_selection"] = available_contracts.copy()
        st.rerun()
with contract_button2:
    if st.button("Clear all contracts", use_container_width=True):
        st.session_state["saved_contract_selection"] = []
        st.rerun()

st.session_state["contract_selection"] = contract_selection
selected_contracts = st.multiselect(
    "Contracts", options=available_contracts, key="contract_selection",
    placeholder="Select contracts to display",
    help="All contracts are selected by default. Remove a contract to exclude it.",
    on_change=save_contract_selection,
)
if not selected_contracts:
    st.warning("No contracts are selected. Select at least one contract.")
    st.stop()

filtered_after_contracts = filtered_before_contracts.loc[
    filtered_before_contracts["MATCHED CONTRACT"].isin(selected_contracts)
].copy()


# ============================================================
# PRODUCT OPTIONS AND SESSION STATE
# ============================================================

available_products = sorted(
    filtered_after_contracts["DISPLAY PRODUCT"].dropna().astype(str)
    .loc[lambda values: values.str.strip().ne("")].unique().tolist()
)
if not available_products:
    st.warning("No products were found for the selected contracts.")
    st.stop()

product_context = (contract_context, tuple(sorted(selected_contracts)))
if st.session_state.get("last_product_context") != product_context:
    st.session_state["product_selection"] = available_products.copy()
    st.session_state["last_product_context"] = product_context
else:
    previous_products = set(st.session_state.get("previous_product_options", []))
    selected_previous = set(st.session_state.get("product_selection", []))
    st.session_state["product_selection"] = [
        product for product in available_products
        if product in selected_previous or product not in previous_products
    ]
st.session_state["previous_product_options"] = available_products.copy()

st.subheader("Product Selection")
product_button1, product_button2, _ = st.columns([1, 1, 4])
with product_button1:
    if st.button("Select all products", use_container_width=True):
        st.session_state["product_selection"] = available_products.copy()
        st.rerun()
with product_button2:
    if st.button("Clear all products", use_container_width=True):
        st.session_state["product_selection"] = []
        st.rerun()

selected_products = st.multiselect(
    "Products", options=available_products, key="product_selection",
    placeholder="Select products to display",
    help="EUGAS products are consolidated to TTF, THE, PEG, NBP, or ZTP.",
)
if not selected_products:
    st.warning("No products are selected. Select at least one product.")
    st.stop()

filtered = filtered_after_contracts.loc[
    filtered_after_contracts["DISPLAY PRODUCT"].isin(selected_products)
].copy()


# ============================================================
# SEARCH FILTER AND DATA QUALITY
# ============================================================

if search:
    search_key = clean_text(search)
    contract_match = clean_text_series(filtered["MATCHED CONTRACT"]).str.contains(search_key, regex=False, na=False)
    reference_match = clean_text_series(filtered["CARGO#/TRADEID"]).str.contains(search_key, regex=False, na=False)
    product_match = clean_text_series(filtered["DISPLAY PRODUCT"]).str.contains(search_key, regex=False, na=False)
    filtered = filtered.loc[contract_match | reference_match | product_match].copy()

unmatched_data = filtered_before_contracts.loc[filtered_before_contracts["MATCHED CONTRACT"].isna()].copy()
unclassified_data = filtered_before_contracts.loc[
    filtered_before_contracts["MATCHED CONTRACT"].notna()
    & filtered_before_contracts["SECTION"].eq("Unclassified")
    & ~tourmaline_aec_mask(filtered_before_contracts)
].copy()

basis_mask = tourmaline_aec_mask(filtered)
matched = filtered.loc[
    ~basis_mask & filtered["MATCHED CONTRACT"].notna() & filtered["SECTION"].isin(section_order)
].copy()

# Put the implied legs in USGAS without adding the booked AEC basis again.
if basis_mask.any():
    basis_rows = filtered.loc[basis_mask].copy()
    aeco_leg = basis_rows.assign(SECTION="USGAS", **{"DISPLAY PRODUCT": "AECO Financial (AEC leg)"})
    hh_leg = basis_rows.assign(
        SECTION="USGAS",
        VOLUME_TBTU=-basis_rows["VOLUME_TBTU"],
        **{"DISPLAY PRODUCT": "HH Financial (AEC leg)"},
    )
    matched = pd.concat([matched, aeco_leg, hh_leg], ignore_index=True)
    if "USGAS" not in section_order:
        section_order = [*section_order, "USGAS"]

tourmaline_breakdown = build_tourmaline_aec_breakdown(filtered, selected_year)
if matched.empty and tourmaline_breakdown.empty:
    st.warning(f"No matched {selected_type_label} exposure records were found for the selected filters.")
    st.stop()


# ============================================================
# DISPLAY MAIN EXPOSURE AND SEPARATE TOURMALINE BREAKDOWN
# ============================================================

if not matched.empty:
    exposure_table, value_columns, subtotal_rows = build_exposure_table(
        matched, section_order, selected_year, selected_type,
    )
    st.subheader(f"{selected_type_label} Exposure: {selected_year} (IFRS Year basis)")
    if selected_type in {"CARGO", "PHYSICAL"}:
        st.caption("Contract Total is shown once per contract and sums its visible rows across all displayed periods and sections.")
    display_table = exposure_table.copy()
    for column in value_columns:
        display_table[column] = display_table[column].map(format_number)
    if "Contract Total" in value_columns:
        display_table.loc[exposure_table["Contract Total"].isna(), "Contract Total"] = ""
    styled_table = style_table(exposure_table, display_table, subtotal_rows, value_columns)
    st.dataframe(styled_table, use_container_width=True, height=750, hide_index=True)
else:
    exposure_table = pd.DataFrame(columns=["Section", "Contract", "Product"])
    value_columns = []
    subtotal_rows = []
    st.info("No rows in the main exposure sections for these filters. Tourmaline is shown separately below.")

if not tourmaline_breakdown.empty:
    st.subheader("Tourmaline physical AECO and financial AEC legs (TBtu)")
    st.caption(
        "AECO Physical is the signed MTM trade. AEC = AECO Financial minus Henry Hub. "
        "Parentheses indicate short exposure. The booked AEC basis is shown for reference "
        "and is not added again to the USGAS subtotal. This breakdown follows the current filters."
    )
    tourmaline_display = tourmaline_breakdown.copy()
    for period in tourmaline_display.columns[1:]:
        tourmaline_display[period] = tourmaline_display[period].map(format_number)
    st.dataframe(tourmaline_display, use_container_width=True, hide_index=True)


# ============================================================
# DATA QUALITY WARNINGS
# ============================================================

if not unmatched_data.empty:
    unmatched_count = unmatched_data["CARGO#/TRADEID"].nunique()
    st.warning(f"{unmatched_count:,} references could not be matched to the 'All cargo refs' worksheet.")
    with st.expander("View unmatched references"):
        st.dataframe(display_exposure_types(unmatched_data[UNMATCHED_COLUMNS]), use_container_width=True, hide_index=True)

if not unclassified_data.empty:
    unclassified_count = unclassified_data["PRODUCT"].nunique()
    st.warning(f"{unclassified_count:,} products could not be assigned to a main section in the {selected_type_label} view.")
    with st.expander("View unclassified products"):
        st.dataframe(display_exposure_types(unclassified_data[UNCLASSIFIED_COLUMNS]), use_container_width=True, hide_index=True)


# ============================================================
# EXCEL DOWNLOAD
# ============================================================

output = BytesIO()
with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
    exposure_table.to_excel(writer, sheet_name="Exposure", index=False)
    workbook = writer.book
    worksheet = writer.sheets["Exposure"]

    header_format = workbook.add_format({
        "bold": True, "font_color": "white", "bg_color": "#111827", "align": "center",
    })
    number_format = workbook.add_format({"num_format": '#,##0.00;(#,##0.00)'})
    subtotal_text_format = workbook.add_format({
        "bold": True, "font_color": "white", "bg_color": "#1F2937",
    })
    subtotal_number_format = workbook.add_format({
        "bold": True, "font_color": "white", "bg_color": "#1F2937",
        "num_format": '#,##0.00;(#,##0.00)',
    })

    for column_number, column_name in enumerate(exposure_table.columns):
        worksheet.write(0, column_number, column_name, header_format)
    worksheet.set_column(0, 0, 14)
    worksheet.set_column(1, 1, 30)
    worksheet.set_column(2, 2, 26)
    if value_columns:
        worksheet.set_column(3, 3 + len(value_columns) - 1, 15, number_format)

    for subtotal_index in subtotal_rows:
        excel_row = subtotal_index + 1
        for column_number in range(len(exposure_table.columns)):
            value = exposure_table.iloc[subtotal_index, column_number]
            if column_number < 3:
                worksheet.write(excel_row, column_number, value, subtotal_text_format)
            elif pd.isna(value):
                worksheet.write_blank(excel_row, column_number, None, subtotal_number_format)
            else:
                worksheet.write_number(excel_row, column_number, float(value), subtotal_number_format)
    worksheet.freeze_panes(1, 3)

    if not tourmaline_breakdown.empty:
        sheet_name = "Tourmaline AEC Legs"
        tourmaline_breakdown.to_excel(writer, sheet_name=sheet_name, index=False)
        leg_sheet = writer.sheets[sheet_name]
        for column_number, column_name in enumerate(tourmaline_breakdown.columns):
            leg_sheet.write(0, column_number, column_name, header_format)
        leg_sheet.set_column(0, 0, 28)
        leg_sheet.set_column(1, len(tourmaline_breakdown.columns) - 1, 13, number_format)
        leg_sheet.freeze_panes(1, 1)

    for diagnostic, columns, sheet_name in [
        (year_mismatches, YEAR_MISMATCH_COLUMNS, "Year Mismatches"),
        (unmatched_data, UNMATCHED_COLUMNS, "Unmatched References"),
        (unclassified_data, UNCLASSIFIED_COLUMNS, "Unclassified Products"),
    ]:
        if not diagnostic.empty:
            display_exposure_types(diagnostic[columns]).to_excel(writer, sheet_name=sheet_name, index=False)


download_year = "All_Years" if selected_year == "All Years" else str(selected_year)
st.download_button(
    label=f"Download {selected_type_label} Exposure Table",
    data=output.getvalue(),
    file_name=f"{selected_type_label}_Contract_Exposure_{download_year}_IFRS_Year.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
)
