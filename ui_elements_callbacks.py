"""
This module handles all callbacks that are relevant the UI elements, except the cytoscape instances.
"""

from dash import Input, Output, State, ClientsideFunction


def register_ui_elements_callbacks(app):
    """
    Register all dash callbacks relevant to ui elements, except cytoscape instances.

    Parameters
    ----------
    app : dash.Dash
        Dash application instance to which the callbacks will be attached.
    """


    """
    Clientside callback: remember_layout_choice(selected, active_view, choices):
    Remember the layout choices for views.

    Parameters
    ----------
    selected : str
        Requested layout from layout-selector ui component.
    active_view : str
        Currently selected view from the graph view selector.
    choices : JS object
        Mapping of view name to layout.

    Returns
    -------
    JS object
        Updated Mapping of view name to layout.
    """
    app.clientside_callback(
        ClientsideFunction(
            namespace='dive_ui',
            function_name='remember_layout_choice'
        ),
        Output('layout-choices', 'data'),
        Input('layout-selector', 'value'),
        State('graph-view-selector', 'value'),
        State('layout-choices', 'data'),
    )
 

    """
    Clientside callback: sync_dropdown_to_view(active_view, choices):
    Synchronize layout dropdown value when switching graph views.

    Parameters
    ----------
    active_view : str
        Currently selected view from the graph view selector.
    choices : JS object
        Mapping of view name to layout.

    Returns
    -------
    str
        Current layout from layout-selector ui component.
    """
    app.clientside_callback(
        ClientsideFunction(
            namespace='dive_ui',
            function_name='sync_dropdown_to_view'
        ),
        Output('layout-selector', 'value'),
        Output('layout-selector', 'options'),
        Input('graph-view-selector', 'value'),
        State('layout-choices', 'data'),
    )


    """
    Clientside callback: add_custom_color(n_clicks, color_input, color_list):
    Add a new custom color to the color store.

    Parameters
    ----------
    n_clicks : int or None
        Number of times the "add color" button has been clicked.
    color_input : str or None
        The color name or identifier entered by the user.
    color_list : list of str or None
        Current list of custom colors stored in custom-colors-store.

    Returns
    -------
    list of str
        Updated list of custom colors.
    """
    app.clientside_callback(
        ClientsideFunction(
            namespace='dive_ui',
            function_name='add_custom_color'
        ),
        Output('custom-colors-store', 'data'),
        Input('add-color-button', 'n_clicks'),
        State('new-color-input', 'value'),
        State('custom-colors-store', 'data'),
        prevent_initial_call=True
    )


    """
    Clientside callback: render_custom_color_dropdowns(colors, coins_data, dies_data, view, options):
    Render dropdowns for every custom color.

    Parameters
    ----------
    colors : list of str or None
        List of custom colors stored in custom-colors-store.
    coins_data : JS object or None
        Stores graph, node and edge attributes from coins.
    dies_data : JS object or None
        Stores graph, node and edge attributes from dies.
    view : str
        Currently selected view from the graph view selector.
    options : list of JS objects
        List of label-value pairs with the options for the drop-down menus

    Returns
    -------
    list of JS objects
        A list of containers, each holding a label and a dropdown for a custom color.
    """
    app.clientside_callback(
        ClientsideFunction(
            namespace='dive_ui',
            function_name='render_custom_color_dropdowns'
        ),
        Output('custom-color-dropdowns', 'children'),
        Input('custom-colors-store', 'data'),
        Input('graph-store-coins', 'data'),
        Input('graph-store-dies', 'data'),
        State('graph-view-selector', 'value'),
        State('color-options', 'data')
    )


    """
    Clientside callback: lightbox(coin_data, die_data, close_clicks, edge_mode):
    Show or hide overlay with image, when nodes are clicked.

    Parameters
    ----------
    coin_data : JS object or None
        Node data for the tapped coin node from coin cytoscape instance.
    die_data : JS object or None
        Node data for the tapped die node from die cytoscape instance.
    close_clicks : int or None
        Number of clicks on the lightbox close button.
    edge_mode : str
        String contains currently selected edge mode for coin-view. Is either front, back or both.

    Returns
    -------
    JS object
        Style object for the lightbox container.
    JS objects
        html.img's components to render inside lightbox body
    """
    app.clientside_callback(
        ClientsideFunction(
            namespace='dive_ui',
            function_name='lightbox'
        ),
        Output('lightbox', 'style'),
        Output('lightbox-body', 'children'),
        Input('cy-coins', 'tapNodeData'),
        Input('cy-dies', 'tapNodeData'),
        Input('lightbox-close', 'n_clicks'),
        State('edge-mode', 'value'),
        prevent_initial_call=True
    )


    """
    Clientside callback: display_node_data(data_coin, data_die):
    Update node-info-box when hovering over nodes.

    Parameters
    ----------
    data_coin : JS object or None
        Node data for hovered over node in coin view.
    data_die : JS object or None
        Node data for hovered over node in die view.

    Returns
    -------
    dash.html.Div or str
        A component showing the node label and a list of attributes or user instructions.
    """
    app.clientside_callback(
        ClientsideFunction(
            namespace='dive_ui',
            function_name='display_node_data'
        ),
        Output('node-info-box', 'children'),
        Input('cy-coins', 'mouseoverNodeData'),
        Input('cy-dies', 'mouseoverNodeData')
    )


    """
    Clientside callback: toggle_reset_selection_button(hidden_store):
    Enable or disable the reset-selection button.

    Parameters
    ----------
    hidden_store : JS object or None
        Stored hidden coin and die information.

    Returns
    -------
    bool
        True if reset-selection button should be disabled, else False.
    """
    app.clientside_callback(
        ClientsideFunction(
            namespace='dive_ui',
            function_name='toggle_reset_selection_button'
        ),
        Output("reset-selection-button", "disabled"),
        Input("hidden-store", "data"),
    )
    

    """
    Clientside callback: export_png(n_clicks, view):
    Triggers PNG export of the current view.

    Parameters
    ----------
    n_clicks : int or None
        Number of clicks on the export button.
    view : str
        Currently selected view from the graph view selector.

    Returns
    -------
    JS object or dash_clientside.no_update
        A generateImage configuration object for coin cytoscape instance if the coin view is active.
    JS object or dash_clientside.no_update
        A generateImage configuration object for die cytoscape instance if the die view is active.
    """
    app.clientside_callback(
        ClientsideFunction(
            namespace='dive_ui',
            function_name='export_png'
        ),
        Output('cy-coins', 'generateImage'),
        Output('cy-dies', 'generateImage'),
        Input('export-png-button', 'n_clicks'),
        State('graph-view-selector', 'value'),
        prevent_initial_call=True
    )


    """
    Clientside callback: set_auto_layout(toggle_value):
    Toggle automatic layout refresh for both views on element change.

    Parameters
    ----------
    toggle_value : list of str
        List contains 'on' if checklist is clicked, else empty.

    Returns
    -------
    bool
        True if auto-layout is enabled for coin-view, else False.
    bool
        True if auto-layout is enabled for die-view, else False
    """
    app.clientside_callback(
        ClientsideFunction(
            namespace='dive_ui',
            function_name='set_auto_layout'
        ),
        Output('cy-coins', 'autoRefreshLayout'),
        Output('cy-dies', 'autoRefreshLayout'),
        Input('auto-layout-toggle', 'value'),
        prevent_initial_call=False
    )


    """
    Clientside callback: close_start_app_overlay(upload_data, upload_new_csv_clicks, test_dive_clicks, start_app_overlay_close_btn):
    Handles visibility of start app overlay.

    Parameters
    ----------
    upload_data : str or None
        base64 encoded string containing uploaded CSV file's content
    upload_new_csv_clicks : int or None
        Number of times the "upload new csv" button has been clicked.
    test_dive_clicks : int or None
        Number of times the "test dive" button has been clicked.
    start_app_overlay_close_btn : int or None
        Number of times the "start app overlay close" button has been clicked.  

    Returns
    -------
    JS object or dash.no_update
        CSS Style object for start-app-overlay.
    """
    app.clientside_callback(
        ClientsideFunction(
            namespace='dive_ui',
            function_name='close_start_app_overlay'
        ),
        Output('start-app-overlay', 'style'),
        Input('load-data-button', 'n_clicks'),
        Input('upload-new-csv', 'n_clicks'),
        Input('test-dive-button', 'n_clicks'),
        Input('start-app-overlay-close-btn', 'n_clicks'),
        prevent_initial_call=True
    )


    """
    Clientside callback: handle_about_overlay(about_btn, about_close_btn):
    Handles visibility of about overlay.

    Parameters
    ----------
    about_btn : int or None
        Number of times the "About" button has been clicked.
    about_close_btn : int or None
        Number of times the "close about" button has been clicked.

    Returns
    -------
    JS object or dash.no_update
        CSS Style object for about-overlay.
    """
    app.clientside_callback(
        ClientsideFunction(
            namespace='dive_ui',
            function_name='handle_about_overlay'
        ),
        Output('about-overlay', 'style'),
        Input("about-btn", "n_clicks"),
        Input("about-close-btn", "n_clicks"),
        prevent_initial_call=True
    )


    """
    Clientside callback: render_upload(upload_signal):
    Renders new upload component on upload

    Parameters
    ----------
    upload_signal : int
        Changes on csv upload

    Returns
    -------
    JS object
        Dash Upload component rendered inside the upload container.
    """
    app.clientside_callback(
        ClientsideFunction(
            namespace='dive_ui',
            function_name='render_upload'
        ),
        Output("upload-container", "children"),
        Input("upload-signal", "data"),
    )

