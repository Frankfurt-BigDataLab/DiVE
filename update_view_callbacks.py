"""
This module handles all callbacks, that are relevant for updating the cytoscape instances, this includes
edge rebuilding, filtering, coloring and layout changes for both coin- and die-view.
"""

from dash import Input, Output, State, ALL, ClientsideFunction



def register_update_view_callbacks(app):
    """
    Register all dash callbacks relevant to updating the cytoscape instances to the app.

    Parameters
    ----------
    app : dash.Dash
        Dash application instance to which the callbacks will be attached.
    """


    """
        Clientside callback: rebuild_edges_on_mode_change(edge_mode, graph_data_coins, cy_elements):
        Rebuild edges in coin-view when the edge-mode changes.

        Parameters
        ----------
        edge_mode : str
            String contains currenty selected edge mode for coin-view. Is either front, back or both.
        graph_data_coins : JS object or None
            stores graph, node and edge attributes from coins.
        cy_elements : list or None
            The Cytoscape coin graph element list.

        Returns
        -------
        list of JSON  
            element list of dash cytoscape instance cy-coins.
    """
    app.clientside_callback(
        ClientsideFunction(
            namespace='dive_view',
            function_name='rebuild_edges_on_mode_change'
        ),
        Output('cy-coins', 'elements', allow_duplicate=True),
        Input('edge-mode', 'value'),
        State('graph-store-coins', 'data'),
        State('cy-coins', 'elements'),
        prevent_initial_call=True
    )


    """
    Clientside callback: collect_filter_values(values_list, contents, ids):
    Collects current selection of all filter dropdowns.

    Parameters
    ----------
    values_list : list of list
        List of selected values for each filter dropdown.
    contents : str or None
        base64 encoded string containing uploaded CSV file's content
    ids : list of JS objects
        List of dropdown component IDs, index key represents attribute name.

    Returns
    -------
    JS object
        Mapping of attribute name to a list of selected values.
    """
    app.clientside_callback(
        ClientsideFunction(
            namespace='dive_view',
            function_name='collect_filter_values'
        ),
        Output('filter-values-store', 'data'),
        Input({'type': 'filter-dropdown', 'index': ALL}, 'value'),
        Input('upload-data', 'contents'),
        State({'type': 'filter-dropdown', 'index': ALL}, 'id'),
        prevent_initial_call=True
    )


    """
        Clientside callback: toggle_visible_view(view):
        Toggle visibility of coin- and die-view (cytoscape instances) and associated UI-controls.

        Parameters
        ----------
        view : str
            Currently selected view from the graph view selector.

        Returns
        -------
        JS object
            Style for the coin Cytoscape instance.
        JS object
            Style for the die Cytoscape instance.
        JS object
            Style for the scale-weighted-edges container.
        JS object
            Style for the edge-mode container.
        JS object
            Style for the color-nodes container.
    """
    app.clientside_callback(
        ClientsideFunction(
            namespace='dive_view',
            function_name='toggle_visible_view'
        ),
        Output('cy-coins', 'style'),
        Output('cy-dies', 'style'),
        Output('scale-weighted-edges-container', 'style'),
        Output('edge-mode-container', 'style'),
        Output('color-nodes-container', 'style'),
        Input('graph-view-selector', 'value'),
        )


    """
        Clientside callback: update_filtered_store(filter_values, graph_store_coins):
        Calculates the ids of the coins to be excluded from the visualization
    
        Parameters
        ----------
        filter_values : list of objects
            List of objects representing the current state of the filter drop-downs.
        graph_data_coins : JS object or None
            stores graph, node and edge attributes from coins.

    
        Returns
        -------
        Array
            List of coin ids to be excluded
    """
    app.clientside_callback(
        ClientsideFunction(
            namespace='dive_view',
            function_name='update_filtered_store'
        ),
        Output('filtered-store', 'data'),
        Input('filter-values-store', 'data'),
        State('graph-store-coins', 'data'),
        prevent_initial_call=True
    )


    """
        Clientside callback: update_hidden_store(show_click, hide_click, unhide_click, view, selected_nodes_coins, selected_nodes_dies, hidden_store, coin_graph, die_graph):
        Update the hidden stores.
        This callback triggers upon any selection button, view change, changes in the dropdown's, changing edge options.
    
        Parameters
        ----------
        show_click : int or None
            Number of clicks on the 'show only selection' button.
        hide_click : int or None
            Number of clicks on the 'hide selection' button.
        unhide_click : int or None
            Number of clicks on the "reset selection" button.
        view : str
            Currently selected view from the graph view selector.
        selected_nodes_coins : list of JS objects or None
            Selected nodes in the coin cytoscape instance.
        selected_nodes_dies : list of JS objects or None
            Selected nodes in the die cytoscape instance.
        coin_graph : JS object or None
            Stores graph, node and edge attributes from coins.
        die_graph : JS object or None
            Stores graph, node and edge attributes from dies.
        hidden_store : JS object or None
            Previously stored hidden coin and die information.
    
        Returns
        -------
        JS object
            Updated hidden coin and die store.
    """
    app.clientside_callback(
        ClientsideFunction(
            namespace='dive_view',
            function_name='update_hidden_store'
        ),
        Output('hidden-store', 'data'),
        Input('show-only-selection-button', 'n_clicks'),
        Input('hide-selection-button', 'n_clicks'),
        Input('reset-selection-button', 'n_clicks'),
        State('graph-view-selector', 'value'),
        State('cy-coins', 'selectedNodeData'),
        State('cy-dies', 'selectedNodeData'),
        State('hidden-store', 'data'),
        State('graph-store-coins', 'data'),
        State('graph-store-dies', 'data')
    )


    """
        Clientside callback: update_color_rules(color_values_list, color_ids):
        Update the color rules stores.
        This callback updates the color-rules-store when a color-drop-down is changed 
    
        Parameters
        ----------
        color_values_list : list of list of str
            Each element in the list is a list of condition strings (looking like attr=value) for a particular color.
            Nodes with the logical conjuction of attribute values should be colored.
        color_ids : list of JS objects
            IDs of the color-dropdown components (used to map to attributes).
    
        Returns
        -------
        Array of JS objects
            Updated color rules store.
    """
    app.clientside_callback(
        ClientsideFunction(
            namespace='dive_view',
            function_name='update_color_rules'
        ),
        Output('color-rules-store', 'data'),
        Input({'type': 'color-dropdown', 'index': ALL}, 'value'),
        State({'type': 'color-dropdown', 'index': ALL}, 'id'),
        prevent_initial_call=True
    )


    """
    Clientside callback: update_styles(upload_new_csv_click, show_click, hide_click, unhide_click, view, color_values_list,
                            edge_mode, scale_weighted_edges, filtered_store, hidden, filter_store, color_ids, graph_data_coins, graph_data_dies,
                            front_column, back_column, front_url_column, back_url_column, selected_nodes_coins,
                            selected_nodes_dies, dies_elements_current):
    Update die elementslist, coin- and die-stylsheet, statistics and hidden stores.
    This callback triggers upon any selection button, view change, changes in the dropdown's, changing edge options.

    Parameters
    ----------
    upload_new_csv_click : int or None
        Number of clicks on the 'upload new csv' button.
    show_click : int or None
        Number of clicks on the 'show only selection' button.
    hide_click : int or None
        Number of clicks on the 'hide selection' button.
    unhide_click : int or None
        Number of clicks on the "reset selection" button.
    view : str
        Currently selected view from the graph view selector.
    color_values_list : list of list of str
        Each element in the list is a list of condition strings (looking like attr=value) for a particular color.
        Nodes with the logical conjuction of attribute values should be colored.
    edge_mode : str
        String contains currenty selected edge mode for coin-view. Is either front, back or both.
    scale_weighted_edges : list
        List contains 'on' if checklist is clicked, else empty.
    color_ids : list of JS object
        IDs of the color-dropdown components (used to map to attributes).
    graph_data_coins : JS object or None
        Stores graph, node and edge attributes from coins.
    graph_data_dies : JS object or None
        Stores graph, node and edge attributes from dies.
    front_column : str or None
        Text in 'front-column' input fields.
    back_column : str or None
        Text in 'front-column' input fields.
    front_url_column : str or None
        Text in 'front-url-column' input fields.
    back_url_column : str or None
        Text in 'back-url-column' input fields.
    selected_nodes_coins : list of JS object or None
        Selected nodes in the coin cytoscape instance.
    selected_nodes_dies : list of JS object or None
        Selected nodes in the die cytoscape instance.
    hidden : JS object or None
        Previously stored hidden coin and die information.
    dies_elements_current : list of JS object or None
        Current elementlist from die cytoscape instance.

    Returns
    -------
    list of JS object
        Stylesheet for the coin cytoscape instance.
    list of JS object
        Stylesheet for the die cytoscape instance.
    dash.html.Div
        Children for the stats box, containing statistics.
    list of JS object
        Elementlist from die cytoscape instance after updating.
    JS object
        Updated stored hidden coin and die information.
    """
    app.clientside_callback(
        ClientsideFunction(
            namespace='dive_view',
            function_name='update_styles'
        ),
        Output('cy-coins', 'stylesheet'),
        Output('cy-dies', 'stylesheet'),
        Output('cy-dies', 'elements', allow_duplicate=True),
        Input('scale-weighted-edges', 'value'),
        Input('filtered-store', 'data'),
        Input('hidden-store', 'data'),
        Input('color-rules-store', 'data'),
        Input('edge-mode', 'value'),
        State('graph-view-selector', 'value'),
        State('graph-store-coins', 'data'),
        State('graph-store-dies', 'data'),
        State('front-column', 'value'),
        State('back-column', 'value'),
        State('front-url-column', 'value'),
        State('back-url-column', 'value'), 
        prevent_initial_call=True
    )


    """
    Clientside callback: update_stats(cy_die_elements, hidden_store, view, graph_data_coins, graph_data_dies, front_column, back_column, front_url_column, back_url_column, edge_mode):
    Update the stats-box
    This callback is triggered when the die graph changes (this includes the coin graph)

    Parameters
    ----------
    cy_die_elements : list of JS objects or None
        Number of clicks on the 'upload new csv' button.
    hidden_store : JS object or None
        Stored hidden coin and die information.
    view : str
        Currently selected view from the graph view selector.
    graph_data_coins : JS object or None
        Stores graph, node and edge attributes from coins.
    graph_data_dies : JS object or None
        Stores graph, node and edge attributes from dies.
    front_column : str or None
        Text in 'front-column' input fields.
    back_column : str or None
        Text in 'front-column' input fields.
    front_url_column : str or None
        Text in 'front-url-column' input fields.
    back_url_column : str or None
        Text in 'back-url-column' input fields.
    edge_mode : str
        String contains currenty selected edge mode for coin-view. Is either front, back or both.

    Returns
    -------
    list of JS objects
        HTML structure for the stats-box

    """
    app.clientside_callback(
        ClientsideFunction(
            namespace='dive_view',
            function_name='update_stats'
        ),
        Output('stats-box', 'children'),
        Input('cy-dies', 'elements'),
        State('hidden-store', 'data'),
        State('graph-view-selector', 'value'),
        State('graph-store-coins', 'data'),
        State('graph-store-dies', 'data'),
        State('front-column', 'value'),
        State('back-column', 'value'),
        State('front-url-column', 'value'),
        State('back-url-column', 'value'),
        State('edge-mode', 'value')
    )   
    

    """
    Clientside callback: set_layout(selected_layout, active_view, auto_layout_toggle):
    Set the layout of the coin and die cytoscape instances.

    Parameters
    ----------
    selected_layout : str
        String contains requested layout from layout-selector ui component.
    active_view : str
        Currently selected view from the graph view selector.
    auto_layout_toggle : list
        List contains 'on' if checklist is clicked, else empty.

    Returns
    -------
    JS object 
        Layout configuration for the coin cytoscape instance
    JS object
        Layout configuration for the die cytoscape instance.
    """
    app.clientside_callback(
        ClientsideFunction(
            namespace='dive_view',
            function_name='set_layout'
        ),
        Output('cy-coins', 'layout'),
        Output('cy-dies', 'layout'),
        Input('layout-choices', 'data'),
        State('graph-view-selector', 'value'),
        State('auto-layout-toggle', 'value'),
        prevent_initial_call=True
    )


