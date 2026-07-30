"""
This module is responsible for creating the first visualizations based on the chosen csv file. It also populates the dropdowns of ui elements.
"""

from dash import Input, Output, State, ctx, no_update, dcc, html
import networkx as nx
import base64, csv, io

from csv_handler import load_graph_from_csv, normalize_key
from graph_handler import add_edges, create_dies_graph, nx_to_elements, enrich_images


def register_create_view_callbacks(app):
    """
    This function registers all relevant callbacks to creating the first visualizations.
    """
    @app.callback(
        Output('csv-approved', 'data'),
        Output('upload-signal', 'data'),
        Input('upload-data', 'contents'),
        Input('test-dive-button', 'n_clicks'),
        State('upload-signal', 'data'),
        prevent_initial_call=True
    )
    def gate_and_decide(contents, test_dive_clicks, upload_signal):
        """
        Originally gatekeeped larger csv files. Right now, it only provides the functionality for the test-dive-button. 

        Parameters
        ----------
        contents : str or None
            base64 encoded string containing uploaded CSV file's content
        test_dive_clicks : int or None
            Number of times the "test dive" button has been clicked.

        Returns
        -------
        csv_approved_data : str or None
            Approved base64 encoded string containing uploaded CSV file's content
        """

        # check which input triggered
        trig = ctx.triggered_id
        upload_signal = upload_signal or 0

        # test dive clicked -> load local test.csv
        if trig == 'test-dive-button' and test_dive_clicks:
            with open('test.csv', 'rb') as f:
                raw = f.read()
            encoded = base64.b64encode(raw).decode('ascii')
            contents = f"data:text/csv;base64,{encoded}"

        return contents, upload_signal + 1
          
        
    @app.callback(
        Output('graph-store-coins', 'data'),
        Output('graph-store-dies', 'data'),
        Output('cy-coins', 'elements'),
        Output('filter-dropdowns', 'children'),
        Output({'type': 'color-dropdown', 'index': 'red'}, 'options'),
        Output({'type': 'color-dropdown', 'index': 'blue'}, 'options'),
        Output({'type': 'color-dropdown', 'index': 'green'}, 'options'),
        Output({'type': 'color-dropdown', 'index': 'red'}, 'value'),
        Output({'type': 'color-dropdown', 'index': 'blue'}, 'value'),
        Output({'type': 'color-dropdown', 'index': 'green'}, 'value'),
        Output('color-options', 'data'),
        Input('upload-signal', 'data'),
        State('csv-approved', 'data'),
        State('front-column', 'value'),
        State('back-column', 'value'),
        State('front-url-column', 'value'),
        State('back-url-column', 'value'),
        State('edge-mode', 'value'),
        prevent_initial_call=True
    )
    def handle_file_upload(upload_signal, contents, front_column, back_column, front_url_column, back_url_column, edge_mode):
        """
        Decodes CSV and builds coin graph and die graph. prepares filter und color options UI

        Parameters
        ----------
        contents : str or None
            Base64 encoded string containing uploaded CSV file's content
        front_column : str or None
            Text in 'front-column' input fields.
        back_column : str or None
            Text in 'front-column' input fields.
            
        front_url_column : str or None
            Text in 'front-url-column' input fields.
        back_url_column : str or None
            Text in 'back-url-column' input fields.
        edge_mode : 'front' or 'back' or 'both' or None
            Selected option from radio buttons for edge mode

        Returns
        -------
        dict
            Stores graph, node and edge attributes from coins.
        dict
            Stores graph, node and edge attributes from dies.
        list of dict  
            Element list of dash cytoscape instance cy-coins.
        list of dash.html.Div
            Contains one div per coin attribute, each with label and dropdown(all possible values).
        list of dict 
            Contains dropdown options with all possible attribute:value combinations for red coloring.
        list of dict  
            Contains dropdown options with all possible attribute:value combinations for blue coloring.
        list of dict  
            Contains dropdown options with all possible attribute:value combinations for green coloring.
        list of dict 
            Contains dropdown selection for red coloring.
        list of dict  
            Contains dropdown selection for blue coloring.
        list of dict  
            Contains dropdown selection for green coloring.
        """

        if not contents:
            return (no_update, no_update, no_update, [], [], [], [], None, None, None, [])
        
        content_type, content_string = contents.split(',')
        decoded = base64.b64decode(content_string)
        coins_graph = load_graph_from_csv(decoded)

        # Normalize the user-provided (or default) column names
        front_key = normalize_key(front_column or "front die")
        back_key = normalize_key(back_column or "back die")
        front_url_key = normalize_key(front_url_column or "front img")
        back_url_key = normalize_key(back_url_column or "back img")

        # build edges according to selected mode
        add_edges(coins_graph, front_key, back_key)

        # maps each attribute to all its values like {attribute -> set(values)} for filter dropdown
        attribute_values = dict()
        # set of  all "attribute=value" strings for color dropdown
        combinations = set()
        for _, data in coins_graph.nodes(data=True):
            for attribute, value in data.items():
                if value is not None:
                    attribute_values.setdefault(attribute, set()).add(value)
                    combinations.add(f"{attribute}={value}")

        # build filter dropdown for every attribute
        filter_ui = [
            html.Div([
                html.Label(f"{attr}"),
                dcc.Dropdown(
                    id={'type': 'filter-dropdown', 'index': attr},
                    options=[{'label': str(val), 'value': str(val)} for val in sorted(vals)],
                    multi=True,
                    searchable=True,
                    placeholder=f"Search {attr} value"
                )
            ])
            for attr, vals in attribute_values.items()
        ]
        # build options for color dropdowns, expects [{'label':displayed text, 'value':returned value}]
        options = [{'label': c, 'value': c} for c in sorted(combinations)]

        # build die-graph with input columns
        dies_graph, _ = create_dies_graph(
            coins_graph, front_col=front_key, back_col=back_key, hidden_coins=[], hidden_dies=[],
            front_url_col=front_url_key, back_url_col=back_url_key
            )

        # cytoscape elements for graphs
        coins_base_elements = nx_to_elements(coins_graph, edge_mode)             # base (no images)

        coins_with_images_elements = enrich_images(coins_graph, coins_base_elements, front_url_key, back_url_key)

        return (
            nx.readwrite.json_graph.node_link_data(coins_graph),
            nx.readwrite.json_graph.node_link_data(dies_graph),
            coins_with_images_elements,
            filter_ui,
            options,
            options,
            options,
            None,
            None,
            None,
            options
        )

