import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(
    page_title="Traffic Stop Records Analysis",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    /* ── Main background ── */
    .stApp { background-color: #FFFFFF; }
    section[data-testid="stMain"] { background-color: #FFFFFF; }
    .block-container { background-color: #FFFFFF; padding-top: 1.5rem; }

    /* ── Sidebar ── */
    [data-testid="stSidebar"] { background-color: #F8F9FA; border-right: 1px solid #DEE2E6; }
    [data-testid="stSidebar"] label, [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] span, [data-testid="stSidebar"] div { color: #343A40 !important; }

    /* ── Typography ── */
    .main-title {
        font-size: 1.7rem; font-weight: 700;
        color: #1B2A4A; letter-spacing: 0.5px;
    }
    .main-subtitle { font-size: 0.88rem; color: #6C757D; margin-top: 3px; }

    /* ── Section headers ── */
    .section-hdr {
        font-size: 0.78rem; font-weight: 700;
        color: #495057; letter-spacing: 2px;
        text-transform: uppercase;
        border-bottom: 2px solid #1B2A4A;
        padding-bottom: 6px; margin: 2rem 0 1rem 0;
    }

    /* ── KPI cards ── */
    .kpi-card {
        background: #F8F9FA; border: 1px solid #DEE2E6;
        border-radius: 8px; padding: 18px 12px; text-align: center;
    }
    .kpi-value { font-size: 1.6rem; font-weight: 700; color: #1B2A4A; }
    .kpi-label { font-size: 0.7rem; color: #6C757D; text-transform: uppercase;
                 letter-spacing: 0.08em; margin-top: 4px; }

    /* ── No data box ── */
    .no-data-box {
        background: #F8F9FA; border: 2px dashed #DEE2E6;
        border-radius: 10px; padding: 60px; text-align: center; margin-top: 30px;
    }
    .no-data-title { font-size: 1.3rem; font-weight: 600; color: #343A40; margin-top: 10px; }
    .no-data-sub { color: #6C757D; font-size: 0.9rem; margin-top: 8px; }

    /* ── Sidebar section labels ── */
    .sb-label { font-size: 0.78rem; font-weight: 600; color: #1B2A4A !important;
                letter-spacing: 1px; text-transform: uppercase; margin: 1rem 0 0.2rem 0; }
</style>
""", unsafe_allow_html=True)

# Clean white chart theme
CHART_THEME = dict(
    plot_bgcolor='#FFFFFF',
    paper_bgcolor='#FFFFFF',
    font_color='#343A40',
    font_family='Arial',
    title_font_color='#1B2A4A',
    title_font_size=13,
    margin=dict(t=40, b=30, l=10, r=10)
)
COLORS = ['#2563EB','#16A34A','#DC2626','#D97706','#7C3AED','#0891B2']
GRID   = dict(gridcolor='#E9ECEF', zerolinecolor='#DEE2E6')


@st.cache_data
def load_data(file):
    return pd.read_csv(file, low_memory=False)


def safe_col(df, *candidates):
    for c in candidates:
        if c in df.columns:
            return c
    return None


def bool_rate(series):
    s = series.copy()
    if s.dtype == bool:
        return s.mean()
    return (s.astype(str).str.strip().str.lower() == 'true').mean()


def vc(series):
    r = series.value_counts(dropna=True)
    return pd.DataFrame({'Label': r.index.astype(str), 'Count': r.values})


def section(icon, title):
    st.markdown(f'<div class="section-hdr">{icon}&nbsp; {title}</div>', unsafe_allow_html=True)


# ════════════════════════════════════════════════════════
#  SIDEBAR
# ════════════════════════════════════════════════════════
st.sidebar.markdown("### 🚗 Open Policing")
st.sidebar.markdown("---")
st.sidebar.markdown('<p class="sb-label">📁 Load Data</p>', unsafe_allow_html=True)

uploaded_file = st.sidebar.file_uploader(
    "Upload .csv file", type=["csv"],
    help="Upload any Stanford Open Policing Project city CSV",
    label_visibility="collapsed"
)

# ════════════════════════════════════════════════════════
#  HEADER
# ════════════════════════════════════════════════════════
st.markdown('<div class="main-title">🚗 Traffic Stop Records Analysis</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="main-subtitle">Interactive analysis of 100M+ US traffic stop records — '
    'race, gender, search, arrest &amp; outcome data &nbsp;|&nbsp; '
    '<a href="https://openpolicing.stanford.edu/data/" target="_blank" style="color:#2563EB;">'
    'Stanford Open Policing Project</a></div>',
    unsafe_allow_html=True
)
st.markdown("<hr style='border:1px solid #DEE2E6; margin:10px 0 0 0'>", unsafe_allow_html=True)

if uploaded_file is None:
    st.markdown("""
    <div class="no-data-box">
        <div style="font-size:3rem">📁</div>
        <div class="no-data-title">No Data Loaded</div>
        <div class="no-data-sub">
            Upload a Stanford Open Policing <b>.csv</b> file using the sidebar.<br>
            Download datasets from:
            <a href="https://openpolicing.stanford.edu/data/" target="_blank" style="color:#2563EB;">
            openpolicing.stanford.edu/data/</a>
        </div>
    </div>""", unsafe_allow_html=True)
    st.stop()

# ════════════════════════════════════════════════════════
#  LOAD
# ════════════════════════════════════════════════════════
with st.spinner("Loading data..."):
    df = load_data(uploaded_file)

# Detect columns
date_col     = safe_col(df, 'date', 'stop_date')
race_col     = safe_col(df, 'subject_race', 'race', 'driver_race')
sex_col      = safe_col(df, 'subject_sex', 'sex', 'driver_gender', 'gender')
age_col      = safe_col(df, 'subject_age', 'age', 'driver_age')
outcome_col  = safe_col(df, 'outcome', 'disposition')
arrest_col   = safe_col(df, 'arrest_made', 'is_arrested')
search_col   = safe_col(df, 'search_conducted')
citation_col = safe_col(df, 'citation_issued')
time_col     = safe_col(df, 'time', 'stop_time')

# ════════════════════════════════════════════════════════
#  SIDEBAR FILTERS
# ════════════════════════════════════════════════════════
st.sidebar.markdown("---")
filtered = df.copy()

if date_col:
    st.sidebar.markdown('<p class="sb-label">📅 Date Range</p>', unsafe_allow_html=True)
    dates = pd.to_datetime(df[date_col], errors='coerce').dropna()
    if not dates.empty:
        mn, mx = dates.min().date(), dates.max().date()
        dr = st.sidebar.slider("Date range", mn, mx, (mn, mx), format="YYYY/MM/DD")
        parsed = pd.to_datetime(df[date_col], errors='coerce')
        filtered = filtered[(parsed >= pd.Timestamp(dr[0])) & (parsed <= pd.Timestamp(dr[1]))]

if race_col:
    st.sidebar.markdown('<p class="sb-label">🏷️ Race / Ethnicity</p>', unsafe_allow_html=True)
    opts = sorted(df[race_col].dropna().unique().tolist())
    sel = st.sidebar.multiselect("Select race(s)", opts, default=opts)
    if sel:
        filtered = filtered[filtered[race_col].isin(sel)]

if sex_col:
    st.sidebar.markdown('<p class="sb-label">👤 Sex</p>', unsafe_allow_html=True)
    opts = sorted(df[sex_col].dropna().unique().tolist())
    sel = st.sidebar.multiselect("Select sex(es)", opts, default=opts)
    if sel:
        filtered = filtered[filtered[sex_col].isin(sel)]

if age_col:
    st.sidebar.markdown('<p class="sb-label">🔢 Driver Age</p>', unsafe_allow_html=True)
    ages = pd.to_numeric(df[age_col], errors='coerce').dropna()
    if not ages.empty:
        amin, amax = int(ages.min()), int(ages.max())
        ar = st.sidebar.slider("Age range", amin, amax, (amin, amax))
        num_age = pd.to_numeric(filtered[age_col], errors='coerce')
        filtered = filtered[(num_age >= ar[0]) & (num_age <= ar[1])]

if outcome_col:
    st.sidebar.markdown('<p class="sb-label">📋 Outcome</p>', unsafe_allow_html=True)
    opts = sorted(df[outcome_col].dropna().unique().tolist())
    sel = st.sidebar.multiselect("Select outcome(s)", opts, default=opts)
    if sel:
        filtered = filtered[filtered[outcome_col].isin(sel)]

st.sidebar.markdown("---")
st.sidebar.markdown(f"**{len(filtered):,}** of **{len(df):,}** records")

# ════════════════════════════════════════════════════════
#  KPI CARDS
# ════════════════════════════════════════════════════════
section("📊", "KEY PERFORMANCE INDICATORS")

total         = len(filtered)
arrest_rate   = f"{bool_rate(filtered[arrest_col])*100:.1f}%"   if arrest_col   else "N/A"
search_rate   = f"{bool_rate(filtered[search_col])*100:.1f}%"   if search_col   else "N/A"
citation_rate = f"{bool_rate(filtered[citation_col])*100:.1f}%" if citation_col  else "N/A"

if age_col:
    avg = pd.to_numeric(filtered[age_col], errors='coerce').mean()
    avg_age = f"{avg:.0f} yrs" if not pd.isna(avg) else "N/A"
else:
    avg_age = "N/A"

if date_col:
    yrs = pd.to_datetime(filtered[date_col], errors='coerce').dt.year.dropna()
    yr_range = f"{int(yrs.min())}–{int(yrs.max())}" if not yrs.empty else "N/A"
else:
    yr_range = "N/A"

kpis = [(f"{total:,}", "Total Stops"), (arrest_rate, "Arrest Rate"),
        (search_rate, "Search Rate"), (citation_rate, "Citation Rate"),
        (avg_age, "Avg Driver Age"), (yr_range, "Year Range")]

for col, (val, lbl) in zip(st.columns(6), kpis):
    col.markdown(
        f'<div class="kpi-card"><div class="kpi-value">{val}</div>'
        f'<div class="kpi-label">{lbl}</div></div>',
        unsafe_allow_html=True
    )

# ════════════════════════════════════════════════════════
#  DRIVER DEMOGRAPHICS
# ════════════════════════════════════════════════════════
section("👤", "DRIVER DEMOGRAPHICS")
col1, col2 = st.columns(2)

if age_col:
    age_data = pd.to_numeric(filtered[age_col], errors='coerce').dropna()
    if not age_data.empty:
        mean_age = age_data.mean()
        fig = go.Figure()
        fig.add_trace(go.Histogram(x=age_data, nbinsx=40,
                                   marker_color='#2563EB', opacity=0.8, name='Age'))
        fig.add_vline(x=mean_age, line_dash='dash', line_color='#DC2626',
                      annotation_text=f'Mean: {mean_age:.1f}',
                      annotation_font_color='#DC2626')
        fig.update_layout(title='Frequency Distribution of Subject Age',
                          xaxis_title='Subject Age', yaxis_title='Frequency',
                          showlegend=False, **CHART_THEME)
        fig.update_xaxes(**GRID)
        fig.update_yaxes(**GRID)
        col1.plotly_chart(fig, use_container_width=True)
    else:
        col1.info("Age data not available after filtering.")
else:
    col1.info("No age column found in this dataset.")

if race_col:
    rc = vc(filtered[race_col])
    rc.columns = ['Race', 'Count']
    fig2 = go.Figure(go.Bar(
        x=rc['Race'], y=rc['Count'],
        marker_color=COLORS[:len(rc)],
        text=rc['Count'], textposition='outside',
        textfont=dict(color='#343A40', size=11)
    ))
    fig2.update_layout(title='Stop Count by Subject Race',
                       xaxis_title='Subject Race', yaxis_title='Count',
                       showlegend=False, **CHART_THEME)
    fig2.update_xaxes(tickangle=-30, **GRID)
    fig2.update_yaxes(**GRID)
    col2.plotly_chart(fig2, use_container_width=True)
else:
    col2.info("No race column found in this dataset.")

# ════════════════════════════════════════════════════════
#  STATISTICAL ANALYSIS
# ════════════════════════════════════════════════════════
section("📈", "STATISTICAL ANALYSIS")
col3, col4 = st.columns(2)

if age_col and race_col:
    plot_df = filtered[[race_col, age_col]].copy()
    plot_df[age_col] = pd.to_numeric(plot_df[age_col], errors='coerce')
    plot_df = plot_df.dropna()
    if not plot_df.empty:
        fig3 = px.box(plot_df, x=race_col, y=age_col,
                      title='Age Distribution by Subject Race',
                      color=race_col, color_discrete_sequence=COLORS)
        fig3.update_layout(showlegend=False,
                           xaxis_title='Subject Race', yaxis_title='Subject Age',
                           **CHART_THEME)
        fig3.update_xaxes(tickangle=-30, **GRID)
        fig3.update_yaxes(**GRID)
        col3.plotly_chart(fig3, use_container_width=True)
    else:
        col3.info("Not enough data for box plot after filtering.")
else:
    col3.info("Age or race column not found.")

if age_col and sex_col:
    plot_df2 = filtered[[sex_col, age_col]].copy()
    plot_df2[age_col] = pd.to_numeric(plot_df2[age_col], errors='coerce')
    plot_df2 = plot_df2.dropna()
    if not plot_df2.empty:
        fig4 = px.violin(plot_df2, x=sex_col, y=age_col,
                         title='Age Distribution by Subject Sex',
                         color=sex_col,
                         color_discrete_sequence=['#2563EB', '#DC2626'],
                         box=True)
        fig4.update_layout(showlegend=False,
                           xaxis_title='Subject Sex', yaxis_title='Subject Age',
                           **CHART_THEME)
        fig4.update_xaxes(**GRID)
        fig4.update_yaxes(**GRID)
        col4.plotly_chart(fig4, use_container_width=True)
    else:
        col4.info("Not enough data for violin plot after filtering.")
else:
    col4.info("Age or sex column not found.")

# ════════════════════════════════════════════════════════
#  FEATURE RELATIONSHIPS
# ════════════════════════════════════════════════════════
section("🔗", "FEATURE RELATIONSHIPS")
col5, col6 = st.columns(2)

if race_col and (arrest_col or search_col):
    rate_rows = []
    for race, grp in filtered.groupby(race_col):
        if arrest_col:
            rate_rows.append({'Race': race, 'Outcome': 'Arrest Rate',
                              'Rate (%)': bool_rate(grp[arrest_col]) * 100})
        if search_col:
            rate_rows.append({'Race': race, 'Outcome': 'Search Rate',
                              'Rate (%)': bool_rate(grp[search_col]) * 100})
    if rate_rows:
        rate_df = pd.DataFrame(rate_rows)
        fig5 = px.bar(rate_df, x='Race', y='Rate (%)', color='Outcome', barmode='group',
                      title='Arrest & Search Rate by Race',
                      color_discrete_sequence=['#2563EB', '#16A34A'])
        fig5.update_layout(**CHART_THEME)
        fig5.update_xaxes(tickangle=-30, **GRID)
        fig5.update_yaxes(**GRID)
        col5.plotly_chart(fig5, use_container_width=True)
else:
    col5.info("Race or outcome columns not found.")

if outcome_col:
    outs = vc(filtered[outcome_col])
    outs.columns = ['Outcome', 'Count']
    fig6 = px.pie(outs, names='Outcome', values='Count',
                  title='Stop Outcome Distribution',
                  color_discrete_sequence=COLORS)
    fig6.update_layout(**CHART_THEME)
    col6.plotly_chart(fig6, use_container_width=True)
else:
    col6.info("No outcome column found.")

# ════════════════════════════════════════════════════════
#  TIME TRENDS
# ════════════════════════════════════════════════════════
if date_col:
    section("📅", "TIME TRENDS")
    try:
        parsed = pd.to_datetime(filtered[date_col], errors='coerce')
        col7, col8 = st.columns(2)

        yearly = parsed.dt.year.value_counts().sort_index()
        yearly_df = pd.DataFrame({'Year': yearly.index.astype(int), 'Stops': yearly.values})
        fig7 = px.line(yearly_df, x='Year', y='Stops', title='Stops Per Year',
                       line_shape='spline', markers=True,
                       color_discrete_sequence=['#2563EB'])
        fig7.update_layout(**CHART_THEME)
        fig7.update_xaxes(**GRID)
        fig7.update_yaxes(**GRID)
        col7.plotly_chart(fig7, use_container_width=True)

        month_names = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
        monthly = parsed.dt.month.value_counts().sort_index()
        monthly_df = pd.DataFrame({
            'Month': [month_names[m-1] for m in monthly.index],
            'Stops': monthly.values, 'Order': monthly.index
        }).sort_values('Order')
        fig8 = px.bar(monthly_df, x='Month', y='Stops', title='Stops by Month',
                      color='Stops', color_continuous_scale='Blues')
        fig8.update_layout(showlegend=False, **CHART_THEME)
        fig8.update_xaxes(**GRID)
        fig8.update_yaxes(**GRID)
        col8.plotly_chart(fig8, use_container_width=True)

        if time_col:
            hours = pd.to_datetime(filtered[time_col], format='%H:%M', errors='coerce').dt.hour
            hourly = hours.value_counts().sort_index()
            hourly_df = pd.DataFrame({'Hour': hourly.index, 'Stops': hourly.values})
            fig9 = px.bar(hourly_df, x='Hour', y='Stops', title='Stops by Hour of Day',
                          color='Stops', color_continuous_scale='Blues')
            fig9.update_layout(showlegend=False, **CHART_THEME)
            fig9.update_xaxes(**GRID)
            fig9.update_yaxes(**GRID)
            st.plotly_chart(fig9, use_container_width=True)
    except Exception as e:
        st.warning(f"Could not render time charts: {e}")

# ════════════════════════════════════════════════════════
#  PAIR PLOT
# ════════════════════════════════════════════════════════
with st.expander("Show Pair Plot (may be slow on large datasets)"):
    num_cols = filtered.select_dtypes(include='number').columns.tolist()
    if len(num_cols) >= 2:
        sample = filtered[num_cols[:5]].dropna().sample(min(2000, len(filtered)), random_state=42)
        if race_col:
            sample[race_col] = filtered[race_col].loc[sample.index]
        fig_p = px.scatter_matrix(sample, dimensions=num_cols[:5],
                                  color=race_col if race_col else None,
                                  color_discrete_sequence=COLORS,
                                  title='Pair Plot of Numeric Features')
        fig_p.update_layout(**CHART_THEME)
        st.plotly_chart(fig_p, use_container_width=True)
    else:
        st.info("Not enough numeric columns for a pair plot.")

# ════════════════════════════════════════════════════════
#  RAW DATA
# ════════════════════════════════════════════════════════
section("📦", "RAW DATA PREVIEW")

if 'raw_rows' not in st.session_state:
    st.session_state.raw_rows = 1000

showing = min(st.session_state.raw_rows, len(filtered))

with st.expander(f"Show filtered data (first {showing:,} rows)", expanded=True):
    st.dataframe(filtered.head(showing), use_container_width=True)
    st.caption(f"Showing {showing:,} of {len(filtered):,} filtered records.")
    if showing < len(filtered):
        if st.button("Load 1,000 more rows"):
            st.session_state.raw_rows += 1000
            st.rerun()
    else:
        st.caption("All records displayed.")
