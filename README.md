# STAT401 TBMM Streamlit Dashboard — Stage 4

This folder contains the Streamlit dashboard code for the STAT401 TBMM written question motions project.

## Expected project structure

Place this dashboard folder in the same project directory that contains `outputs/`:

```text
project_folder/
├── outputs/
│   ├── cleaned_data/
│   └── rq_analysis/
│       └── tables/
└── streamlit_dashboard_stage4/
    ├── app.py
    ├── pages/
    ├── utils/
    └── requirements.txt
```

The dashboard expects these Stage 3 outputs:

```text
outputs/rq_analysis/tables/
```

It also works if you set the environment variable `TBMM_OUTPUTS_DIR` or manually edit the outputs path in the sidebar.

## Install dependencies

```bash
pip install -r requirements.txt
```

## Run the dashboard

From inside this folder:

```bash
streamlit run app.py
```

Then open the local URL shown in the terminal.

## Notes

- Unit of analysis: question-level.
- Motion-level counts use unique `motion_id`.
- Monthly trend pages use complete months only because boundary months may be incomplete.
- Response rates exclude pending/withdrawn records from finalized denominators.
- MP province is metadata/electoral location, not a province extracted from the question text.
