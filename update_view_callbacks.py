"""
This module handles all callbacks, that are relevant for updating the cytoscape instances, this includes
edge rebuilding, filtering, coloring and layout changes for both coin- and die-view.
"""

from dash import Input, Output, State, no_update, ALL, html
import networkx as nx

from csv_handler import normalize_key
from graph_handler import create_dies_graph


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
        graph_data_coins : dict or None
            stores graph, node and edge attributes from coins.
        cy_elements : list or None
            The Cytoscape coin graph element list.

        Returns
        -------
        list of dict  
            element list of dash cytoscape instance cy-coins.
    """
    app.clientside_callback(
        """
        function(edge_mode, graph_data_coins, cy_elements) {

            // Abort execution when graph store is empty
            if (!graph_data_coins) {
                return dash_clientside.no_update;
            }

            // Create new element list
            var elements = [];

            // Remove all edges from the current element list
            for (const element of cy_elements) {
                // The source attribute is only present when the element is an edge
                if (!element['data']['source']) {
                    // Add the node to the element list
                    elements.push(element);
                }
            }

            // Load the new edges from the graph store, depending on the edge_mode
            for (const edge of graph_data_coins['links']) {
                // Check whether the edge matches the edge_mode
                if (edge['attr'] == edge_mode) {
                    // Create a new element for the Cytoscape element list
                    var newElement = new Object({});
                    // Cytoscape expects the element under the 'data' attribute
                    newElement['data'] = edge;
                    elements.push(newElement);
                }
            }
            
            return elements;
        }
        """,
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
    ids : list of dict
        List of dropdown component IDs, index key represents attribute name.

    Returns
    -------
    dict
        Mapping of attribute name to a list of selected values.
    """
    app.clientside_callback(
        """
        function(values_list, contents, ids) {

            if (dash_clientside.callback_context.triggered_id == 'upload-data' || !ids) {
                return {};
            }

            const result = new Object({});

            for (let ix = 0; ix < ids.length; ++ix) {
                const id = ids[ix];
                const values = values_list[ix];
                if (values) {
                    result[id['index']] = values.map(String);
                }
            }            
            return result;

        }
        """,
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
        dict
            Style for the coin Cytoscape instance.
        dict
            Style for the die Cytoscape instance.
        dict
            Style for the scale-weighted-edges container.
        dict
            Style for the edge-mode container.
        dict
            Style for the color-nodes container.
    """
    app.clientside_callback(
        """
        function(view) {

            // Prepare the style objects
            var obj_cy_coins = new Object({'width': '100%', 'height': '100%'});
            var obj_cy_dies = new Object({'width': '100%', 'height': '100%'});
            var obj_scale_weighted_edges_container = new Object({});
            var obj_edge_mode_container = new Object({});
            var obj_color_nodes_container = new Object({});

            if (view == 'dies') {
                // Hide the coin view, the edge-mode and the color nodes containers 
                obj_cy_coins['display'] = 'none';
                obj_cy_dies['display'] = 'block';
                obj_scale_weighted_edges_container['display'] = 'block';
                obj_edge_mode_container['display'] = 'none';
                obj_color_nodes_container['display'] = 'none';
            } else {
                // Hide the die view and the scale edges container
                obj_cy_coins['display'] = 'block';
                obj_cy_dies['display'] = 'none';
                obj_scale_weighted_edges_container['display'] = 'none';
                obj_edge_mode_container['display'] = 'block';
                obj_color_nodes_container['display'] = 'block';
            }
            return [obj_cy_coins, obj_cy_dies, obj_scale_weighted_edges_container, obj_edge_mode_container, obj_color_nodes_container];
        
        }
        """,
        Output('cy-coins', 'style'),
        Output('cy-dies', 'style'),
        Output('scale-weighted-edges-container', 'style'),
        Output('edge-mode-container', 'style'),
        Output('color-nodes-container', 'style'),
        Input('graph-view-selector', 'value'),
        )


    # Clientside callback: update_fildered_store
    app.clientside_callback(
        """
            function(filter_values, graph_store_coins) {

                var filtered_store = [];

                if (!graph_store_coins) {
                    return dash_clientside.no_update;
                }

                const hidePairs = new Set();

                for (const key of Object.keys(filter_values)) {
                    for (const value of filter_values[key]) {
                        hidePairs.add(key + '|' + value);    
                    }
                }

                const nodes = graph_store_coins['nodes'];

                for (const node of nodes) {
                    for (const key of Object.keys(node)) {
                        const value = key + '|' + node[key];
                        if (hidePairs.has(value)) {
                            filtered_store.push(node['id']);
                        }
                    }
                }

                return filtered_store;

            }
        """,
        Output('filtered-store', 'data'),
        Input('filter-values-store', 'data'),
        State('graph-store-coins', 'data'),
        prevent_initial_call=True
    )


    # Clientside callback: update_hidden_store
    app.clientside_callback(
        """
        function(show_click, hide_click, unhide_click, view, selected_nodes_coins, selected_nodes_dies, hidden_store, coin_graph, die_graph) {

            if (!hidden_store) {
                return dash_clientside.no_update;
            }
            
            var hidden_store_coins = new Set(hidden_store['coins'] || []);
            var hidden_store_dies = new Set(hidden_store['dies'] || []);

            const trigger = dash_clientside.callback_context.triggered_id;

            if (trigger == 'reset-selection-button') {
                hidden_store_coins = new Set();
                hidden_store_dies = new Set();
            } else if (trigger == 'hide-selection-button') {
                if (view == 'coins') {
                    for (const coin of selected_nodes_coins || []) {
                        if (coin['id']) {
                            hidden_store_coins.add(String(coin['id']));
                        }
                    }
                } else if (view == 'dies') {
                    for (const die of selected_nodes_dies || []) {
                        if (die['id']) {
                            hidden_store_dies.add(String(die['typ']) + '|' + String(die['id']));
                        }
                    }
                }
            } else if (trigger == 'show-only-selection-button') {
                if (view == 'coins') {

                    var remove_coins = new Set(coin_graph['nodes'].map((node) => node['id']) || []);

                    for (const coin of selected_nodes_coins || []) {
                        if (coin['id']) {
                            remove_coins.delete(String(coin['id']));
                        }
                    }

                    hidden_store_coins = hidden_store_coins.union(remove_coins);

                } else if (view == 'dies') {
                
                    var remove_dies = new Set(die_graph['nodes'].map((node) => String(node['typ']) + '|' + String(node['id'])) || []);
                    
                    console.info(remove_dies);

                    for (const die of selected_nodes_dies || []) {
                        if (die['id']) {
                            remove_dies.delete(String(die['typ']) + '|' + String(die['id']));
                        }
                    }

                    hidden_store_dies = remove_dies;

                }
            }

            return {'coins' : Array.from(hidden_store_coins), 'dies' : Array.from(hidden_store_dies)};
            
        }
        """,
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

    # Clientside callback: update_color_rules
    app.clientside_callback(
        """
        function(color_values_list, color_ids) {

            var color_rules = [];

            for (let ix = 0; ix < color_ids.length; ++ix) {
                var color_id = color_ids[ix]['index'];
                var conditions = color_values_list[ix] || [];
                for (const condition of conditions) {
                    
                    const attribute = condition.split('=')[0] || undefined;
                    const value = condition.split('=')[1] || undefined;

                    if (attribute && value) {
                        const obj_condition = new Object({
                            'selector' : 'node[' + attribute + '="' + value + '"]',
                            'style': {'border-color': color_id,}
                        });

                        color_rules.push(obj_condition);
                    }
                }
            }

            return color_rules;
        }
        """,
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
    filter_store : dict
        Mapping of attribute name to a list of selected values.
    edge_mode : str
        String contains currenty selected edge mode for coin-view. Is either front, back or both.
    scale_weighted_edges : list
        List contains 'on' if checklist is clicked, else empty.
    color_ids : list of dict
        IDs of the color-dropdown components (used to map to attributes).
    graph_data_coins : dict or None
        Stores graph, node and edge attributes from coins.
    graph_data_dies : dict or None
        Stores graph, node and edge attributes from dies.
    front_column : str or None
        Text in 'front-column' input fields.
    back_column : str or None
        Text in 'front-column' input fields.
    front_url_column : str or None
        Text in 'front-url-column' input fields.
    back_url_column : str or None
        Text in 'back-url-column' input fields.
    selected_nodes_coins : list of dict or None
        Selected nodes in the coin cytoscape instance.
    selected_nodes_dies : list of dict or None
        Selected nodes in the die cytoscape instance.
    hidden : dict or None
        Previously stored hidden coin and die information.
    dies_elements_current : list of dict or None
        Current elementlist from die cytoscape instance.

    Returns
    -------
    list of dict
        Stylesheet for the coin cytoscape instance.
    list of dict
        Stylesheet for the die cytoscape instance.
    dash.html.Div
        Children for the stats box, containing statistics.
    list of dict
        Elementlist from die cytoscape instance after updating.
    dict
        Updated stored hidden coin and die information.
    """
    app.clientside_callback(
        """
        function(upload_new_csv_click, scale_weighted_edges, filtered_store, hidden, color_rules, view, edge_mode, graph_data_coins, graph_data_dies, front_column, back_column, front_url_column, back_url_column, dies_elements_current) {

            const trigger = dash_clientside.callback_context.triggered_id;

            if (trigger == 'upload-new-csv' || !graph_data_coins) {
                return [dash_clientside.no_update, dash_clientside.no_update, dash_clientside.no_update];
            }

            const key_map = graph_data_coins['graph']['key_map'];

            const front_key = key_map[front_column || 'front die'];
            const back_key = key_map[back_column || 'back die'];
            const front_url_key = key_map[front_url_column || 'front img'] ;
            const back_url_key = key_map[back_url_column || 'back img'] ;

            const filtered_coins = new Set(filtered_store);

            const hidden_store_coins = new Set(hidden['coins']).union(filtered_coins);
            const hidden_store_dies = hidden['dies'];
            const hidden_store_dies_ids = new Set(hidden_store_dies.map((element) => element.split('|')[1]));

            const coin_graph_nodes = graph_data_coins['nodes'];
            const die_graph_nodes = graph_data_dies['nodes'];

            const coin_graph_edges = graph_data_coins['links'];
            const die_graph_edges = graph_data_dies['links'];


            // Define the base stylesheet for the coin graph
            var stylesheetCoins = [
                {
                    'selector': 'node', 
                    'style': {
                        'label': 'data(label)',
                        'width': 200, 
                        'height': 200,
                        'border-width': 4, 
                        'border-color': 'black'
                    }
                },
                {
                    'selector': 'edge',
                    'style': {
                        'label': 'data(label)',
                        'font-size': 12,
                        'min-zoomed-font-size': 8,
                        'text-rotation': 'autorotate',
                        'line-color': 'black',
                        'text-margin-y': -10,
                        'width': 2,
                    }
                },
                {
                    'selector': ':selected', 
                    'style': {
                        'border-width': 8, 
                        "background-color": "#999"
                    }
                }
                ];

            // Add images depending on edge mode
            if (edge_mode == 'back' || edge_mode == 'both') {
                stylesheetCoins.push({
                'selector': 'node[bg_back]',
                'style': {
                    'background-image': 'data(bg_back)',
                    'background-fit': 'cover',   
                    'background-clip': 'node',
                    'background-opacity': 1,
                }
            });
            }

            if (edge_mode == 'front' || edge_mode == 'both') {
                stylesheetCoins.push({
                'selector': 'node[bg_front]',
                'style': {
                    'background-image': 'data(bg_front)',
                    'background-fit': 'cover',   
                    'background-clip': 'node',
                    'background-opacity': 1,
                }
            });
            }

            if (edge_mode == 'both') {
                stylesheetCoins.push({
                'selector': 'node[bg_split]',
                'style': {
                    'background-image': 'data(bg_split)',
                    'background-fit': 'cover',   
                    'background-clip': 'node',
                    'background-opacity': 1,
                }
            });
            }

            // Define the base stylesheet for the die graph

            var stylesheetDies = [
                {
                    'selector': 'node', 
                    'style': {
                        'label': 'data(label)'
                    }
                },
                {
                    'selector': 'edge',
                    'style': {
                        'label': 'data(weight)',
                        'font-size': 12,
                        'min-zoomed-font-size': 8,
                        'text-rotation': 'autorotate',
                        'line-color': 'black',
                        'text-margin-y': -15,
                        'width': 2,
                        'border-color': 'black'
                    }
                },
                {
                    'selector': 'node[bg_die]', 
                    'style': {
                        'background-image': 'data(bg_die)',
                        'background-fit': 'cover',
                        'background-opacity': 1,
                        'width': 200,
                        'height': 200,
                        'border-width': 4,
                        'text-background-color': '#ffffff',
                        'text-background-opacity': 0.5,
                        'text-background-shape': 'round-rectangle'
                    }
                },
                {
                    'selector': ':selected', 
                    'style': {
                        'border-width': 8, 
                        "background-color": "#999"
                    }
                },
                ]


            for (const color_rule of color_rules) {
                stylesheetCoins.push(color_rule);
            }    
            
            var edge_weights = new Map();
            var max_edge_weight = 0;

            for (const coin of coin_graph_nodes) {
                if (hidden_store_coins.has(coin['id'])) {
                    stylesheetCoins.push(
                        {'selector': 'node[id="' + coin['id'] + '"]', 'style': {'display': 'none'}}
                    );
                } else {
                    var key = coin[front_key] + "|" + coin[back_key];
                    edge_weights.set(key, edge_weights.get(key) + 1 || 1);
                    max_edge_weight = edge_weights.get(key) > max_edge_weight ? edge_weights.get(key) : max_edge_weight;
                }

            }

            for (const die of die_graph_nodes) {
                if (hidden_store_dies_ids.has(die['id'])) {
                    stylesheetDies.push(
                        {'selector': 'node[id="' + die['id'] + '"]', 'style': {'display': 'none'}}
                    );
                    stylesheetCoins.push(
                        {'selector': 'node[' + die['typ'] + '="' + die['id'] + '"]', 'style': {'display': 'none'}}
                    );
                    
                } 
            }

            if ((scale_weighted_edges || []).indexOf('on') != -1) {
                console.info('scale on');
                stylesheetDies.push({
                    'selector': 'edge',
                    'style': {
                        'width': 'mapData(weight, 0, ' + max_edge_weight + ', 1, 20)'
                    }
                })
            }
            
            var cy_die_graph = [];

            var skipped_dies = new Set();

            console.info(hidden_store_coins);

            for (const node of die_graph_nodes) {
                console.info(node);
                var obj_data = structuredClone(node);
                obj_data['label'] = obj_data['id'];

                var coin_list = new Set();
                
                for (const coin_id of node['coin_ids']) {
                    if (!hidden_store_coins.has(coin_id)) {
                        coin_list.add(coin_id);
                    }
                }

                obj_data['coin_ids'] = Array.from(coin_list);

                if (obj_data['coin_ids'].length != 0) {
                    cy_die_graph.push({'data': obj_data});
                } else {
                    skipped_dies.add(obj_data['id']);
                }
            }

            for (const link of graph_data_dies['links']) {
                var obj_data = structuredClone(link);

                const source = obj_data['source'];
                const target = obj_data['target'];
                
                const edge_weight = (edge_weights.get(source + '|' + target) || 0) + (edge_weights.get(target + '|' + source) || 0) ;
                obj_data['weight'] = edge_weight
                
                if (edge_weight > 0 && !skipped_dies.has(source) && !skipped_dies.has(target)) {
                    cy_die_graph.push({data: obj_data});
                }
            }

            return [stylesheetCoins, stylesheetDies, cy_die_graph];
        }
        
        """,
        Output('cy-coins', 'stylesheet'),
        Output('cy-dies', 'stylesheet'),
        Output('cy-dies', 'elements', allow_duplicate=True),
        Input('upload-new-csv', 'n_clicks'),
        Input('scale-weighted-edges', 'value'),
        Input('filtered-store', 'data'),
        Input('hidden-store', 'data'),
        Input('color-rules-store', 'data'),
        State('graph-view-selector', 'value'),
        State('edge-mode', 'value'),
        State('graph-store-coins', 'data'),
        State('graph-store-dies', 'data'),
        State('front-column', 'value'),
        State('back-column', 'value'),
        State('front-url-column', 'value'),
        State('back-url-column', 'value'),
        State('cy-dies', 'elements'),   
        prevent_initial_call=True
    )


    @app.callback(
        Output('stats-box', 'children'),
        Input('hidden-store', 'data'),
        Input('filter-values-store', 'data'),
        State('graph-view-selector', 'value'),
        State('graph-store-coins', 'data'),
        State('graph-store-dies', 'data'),
        State('front-column', 'value'),
        State('back-column', 'value'),
        State('front-url-column', 'value'),
        State('back-url-column', 'value'),
        State('edge-mode', 'value')
    )   
    def update_stats(hidden_store, filter_values, view, graph_data_coins, graph_data_dies, front_column, back_column, front_url_column, back_url_column, edge_mode):
        
        if not graph_data_coins or not graph_data_dies:
            return no_update
        
        front_key = normalize_key(front_column or "front die")
        back_key = normalize_key(back_column or "back die")
        front_url_key = normalize_key(front_url_column or "front img")
        back_url_key = normalize_key(back_url_column or "back img")
        
        coin_graph_full = nx.readwrite.json_graph.node_link_graph(graph_data_coins)
        die_graph_full = nx.readwrite.json_graph.node_link_graph(graph_data_dies)


        # apply attribute based filter to coin graph
        hide_nodes_by_attr = set()
        if filter_values:
            for attr, values in filter_values.items():
                for node_id, node_data in coin_graph_full.nodes(data=True):
                    if attr in node_data and str(node_data[attr]) in values:
                        hide_nodes_by_attr.add(node_id)
        visible_coins = [node_id for node_id in coin_graph_full.nodes if node_id not in hide_nodes_by_attr]
        coin_graph_filtered = coin_graph_full.subgraph(visible_coins).copy()

        hidden_store_coins = hidden_store.get("coins", []) # list of coin ids (str)
        hidden_store_dies = [{"id": x.split('|')[1], "typ": x.split('|')[0]} for x in hidden_store.get("dies", [])]  # list of die obj like {"id":, .., "typ":, ...,}

        dies_graph, biggest_edge_weight = create_dies_graph(coin_graph_filtered, front_key, back_key, hidden_store_coins, hidden_store_dies, front_url_key, back_url_key)
        

        # compute stats
        count_coins = coin_graph_filtered.number_of_nodes() - len(hidden_store_coins)
        count_dies = dies_graph.number_of_nodes() - len(hidden_store_dies)




        if view == 'coins':
            components = nx.number_connected_components(coin_graph_full) if count_coins else 0
        else:
            components = nx.number_connected_components(die_graph_full) if count_dies else 0

        def _stats_list(items):
            return html.Ul([html.Li(it) for it in items], style={'margin': 0, 'paddingLeft': '18px'})

        stats_children = html.Div([
            _stats_list([
                f"Coins: {count_coins}",
                f"Dies: {count_dies}",
                f"Connected components: {components}",
            ])
        ])
        return stats_children
    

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
    dict 
        Layout configuration for the coin cytoscape instance
    dict
        Layout configuration for the die cytoscape instance.
    """
    app.clientside_callback(
        """
        function(selected_layout, active_view, auto_layout_toggle) {

            // If indexOf returns -1, auto layout is deactivated
            //const auto_enabled = (auto_layout_toggle || []).indexOf('on') != -1;

            // Prepare layout data object
            var obj_layout = new Object({'name': selected_layout, 'fit': true, 'padding': 30});

            // Depending on the selected layout, add additional data for cytoscape
            switch (selected_layout) {
                case 'concentric':
                    obj_layout['minNodeSpacing'] = 30;
                    break;
                case 'grid':
                    obj_layout['avoidOverlap'] = true;
                    break;
                case 'circle':
                    obj_layout['avoidOverlap'] = true;
                    break;
                case 'cose':
                    obj_layout['randomize'] = false;
                    break;
                case 'cose-bilkent':
                    obj_layout['randomize'] = false;
                    obj_layout['idealEdgeLength'] = 240;
                    obj_layout['edgeElasticity'] = 0.45;
                    obj_layout['nodeRepulsion'] = 12000;
                    obj_layout['nestingFactor'] = 0.1;
                    obj_layout['gravity'] = 0.25;
                    obj_layout['numIter'] = 2500;
                    obj_layout['tile'] = true;
                    obj_layout['tilingPaddingVertical'] = 20;
                    obj_layout['tilingPaddingHorizontal'] = 20;
                    obj_layout['gravityRange'] = 3.8;
                    obj_layout['gravityCompound'] = 1.0;
                    obj_layout['gravityRangeCompound'] = 3.0;
                    obj_layout['animate'] = false;
                    break;
                case 'dagre':
                    obj_layout['rankDir'] = 'LR';          // LR (left→right) or TB (top→bottom)
                    obj_layout['rankSep'] = 180;           // separation between ranks (rows and columns)
                    obj_layout['nodeSep'] = 60;            // separation within a rank
                    obj_layout['edgeSep'] = 20;
                    obj_layout['ranker'] = 'network-simplex';
                    obj_layout['animate'] = false;
                    break;
                case 'klay':
                    obj_layout['animate'] = false;
                    const obj_klay = new Object({
                        'direction': 'RIGHT',        // RIGHT, DOWN, LEFT, UP
                        'nodePlacement': 'LINEAR_SEGMENTS',
                        'edgeRouting': 'ORTHOGONAL', 
                        'spacing': 60,               
                        'borderSpacing': 20,
                        'crossingMinimization': 'LAYER_SWEEP'});
                    obj_layout['klay'] = obj_klay;
                    break;
            } 

            if (active_view == 'coins') {
                return [obj_layout, dash_clientside.no_update];
            } else if (active_view == 'dies') {
                return [dash_clientside.no_update, obj_layout];
            } else {
                return [dash_clientside.no_update, dash_clientside.no_update];
            }

        }

        """,
        Output('cy-coins', 'layout'),
        Output('cy-dies', 'layout'),
        Input('layout-selector', 'value'),
        State('graph-view-selector', 'value'),
        State('auto-layout-toggle', 'value'),
        prevent_initial_call=True
    )


