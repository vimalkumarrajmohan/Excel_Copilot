import os
import re
import io
import sys
import yaml
import pandas as pd
import streamlit as st

from dotenv import load_dotenv
from crew import ExcelAnalystCrew
from agents import StreamToExpander

load_dotenv()
result = None

st.set_page_config(page_title = "Excel Analyst Copilot",
                   layout = "wide",
                   initial_sidebar_state = "expanded")

st.title("Excel Analyst Copilot")


if 'uploaded_files' not in st.session_state:
    st.session_state['uploaded_files'] = {}
if 'history' not in st.session_state:
    st.session_state['history'] = []
if "selected_file" not in st.session_state:
    st.session_state.selected_file = None
if 'history' not in st.session_state:
    st.session_state['history'] = []
if "code_template" not in st.session_state:
    st.session_state.code_template = """
                                        from openpyxl import load_workbook

                                        # Loading excel in workbook format with (data_only=False) so that cells containing formulas (e.g. total) are preserved as formulas.
                                        wb = load_workbook(file_path, data_only=False)
                                        ws = wb.active

                                        # To find the cell with formulas
                                        for row in ws.iter_rows():
                                            for cell in row:
                                                if isinstance(cell.value, str) and cell.value.startswith("="):
                                                    print(f"Cell {cell.coordinate} has formula : {cell.value}")

                                        # List of Columns to be converted or edited
                                        columns_to_edit = [column_1, column_2]      # Column names based on users query

                                        # Finding the index of the column as we cannot extrat the column values using column names in workbook
                                        headers = [cell.value for cell in ws[1]]
                                        columns_to_edit_idx = []
                                        for column_to_edit in columns_to_edit:
                                            if column_to_edit in headers:
                                                columns_to_edit_idx.append(headers.index(column_to_edit) + 1)

                                        # Iterating through cells of a particular column and verify the presence of formula if not then appy logic on that cell
                                        for row in ws.iter_rows(min_row=2):
                                            for cell in row:
                                                if cell.col_idx in columns_to_edit_idx:
                                                    if not (isinstance(cell.value, str) and cell.value.startswith("=")):
                                                        if cell.value is not None:
                                                            ***CUSTOM LOGIC***            # custom logic based on query

                                        # Save the updated excel
                                        wb.save(f"updated_{os.path.basename(file_path)}")
                                    """


with st.sidebar:
    st.header("Upload and Display Excel File")
    uploaded_files = st.file_uploader("Upload Excel Files", accept_multiple_files=True, type=['xlsx'])

    if uploaded_files:
        selected_file_name = st.selectbox("Select a Excel file", options=[file.name for file in uploaded_files])
        output_file_name = f"updated_{os.path.basename(selected_file_name)}"

        if st.button("Select File"):
            for file in uploaded_files:
                if file.name == selected_file_name:
                    st.session_state['selected_file'] = pd.read_excel(file)
                    st.success(f"Loaded file: {selected_file_name}")

    if st.session_state['selected_file'] is not None:
        st.dataframe(st.session_state['selected_file'])

    if st.button("Clear Cache", key="clear_cache"):
        st.session_state.clear()
   

if 'selected_file' in st.session_state and uploaded_files:

    with st.container():
        with st.form(key = 'query_form', clear_on_submit = True):
            user_input = st.text_input("Query:", key = 'input')
            submit_button = st.form_submit_button(label = 'Send')

        if submit_button and user_input:
            with st.status("🤖 **Agents at work...**", state = "running", expanded = True):
                sys.stdout = StreamToExpander(st)
                excel_analyst_crew = ExcelAnalystCrew(query = user_input, code_template = st.session_state.code_template,)
                result = excel_analyst_crew.run(user_input)

    if result:
        code_pattern = r"```python\n(.*?)```"
        match = re.search(code_pattern, result.raw, re.DOTALL)
        if match:
            code = match.group(1)
            exec(code)

        if os.path.exists(output_file_name):
            df = pd.read_excel(output_file_name)
            st.dataframe(df)
        else:
            print("File does not exist in the folder.")

           