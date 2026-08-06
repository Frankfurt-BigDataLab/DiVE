"""
This module handles all callbacks, that are relevant for updating the cytoscape instances, this includes
edge rebuilding, filtering, coloring and layout changes for both coin- and die-view.
"""

from dash import Input, Output, State, ALL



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
        """
        function(edge_mode, graph_data_coins, cy_elements) {

            // Abort execution when graph store is empty
            if (!graph_data_coins) {
                return dash_clientside.no_update;
            }

            // Create new element list
            var elements = [];

            // Only add nodes to the new element list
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
    ids : list of JS objects
        List of dropdown component IDs, index key represents attribute name.

    Returns
    -------
    JS object
        Mapping of attribute name to a list of selected values.
    """
    app.clientside_callback(
        """
        function(values_list, contents, ids) {

            // If new data is uploaded or no filter drop-downs are available, empty the store
            if (dash_clientside.callback_context.triggered_id == 'upload-data' || !ids) {
                return {};
            }

            // Prepare the result object
            const obj_result = new Object({});

            // Iterate through all filter drop-downs
            for (let ix = 0; ix < ids.length; ++ix) {
                // Collect id and list of values
                const id = ids[ix];
                const values = values_list[ix];
                if (values) {
                    // Add the stringified values to the result object
                    obj_result[id['index']] = values.map(String);
                }
            }            

            return obj_result;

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
        """
            function(filter_values, graph_store_coins) {

                // Prepare the result array
                var result = [];

                // If graph store is empty, change nothing
                if (!graph_store_coins) {
                    return dash_clientside.no_update;
                }

                // Stores hide conditions as key-value pairs
                const hidePairs = new Set();

                // Iterate through the keys of the filter-values-store
                for (const key of Object.keys(filter_values)) {
                    
                    // For each value, add the pair key|value to the hidePairs set
                    for (const value of filter_values[key]) {
                        hidePairs.add(key + '|' + value);    
                    }
                }

                // Load the nodes from the coin graph store
                const nodes = graph_store_coins['nodes'];

                for (const node of nodes) {
                    // For each node, iterate through its attributes
                    for (const key of Object.keys(node)) {
                        // Determine the key|value pair
                        const value = key + '|' + node[key];
                        // If the key|value pair is in the conditions set, add the coin id to the result array
                        if (hidePairs.has(value)) {
                            // Coin matches a hide criterion
                            result.push(node['id']);
                        }
                    }
                }

                return result;

            }
        """,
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
        """
        function(show_click, hide_click, unhide_click, view, selected_nodes_coins, selected_nodes_dies, hidden_store, coin_graph, die_graph) {

            if (!hidden_store) {
                // Hidden store net yet initialized
                return dash_clientside.no_update;
            }
            
            // Use sets to avoid duplicates
            var hidden_store_coins = new Set(hidden_store['coins'] || []);
            var hidden_store_dies = new Set(hidden_store['dies'] || []);

            const trigger = dash_clientside.callback_context.triggered_id;

            if (trigger == 'reset-selection-button') {
                // Empty the hidden store
                hidden_store_coins = new Set();
                hidden_store_dies = new Set();
            } else if (trigger == 'hide-selection-button') {
                // Differentiate between coin and die view
                if (view == 'coins') {
                    // Add the ids of all selected coins to the hidden coins set
                    for (const coin of selected_nodes_coins || []) {
                        if (coin['id']) {
                            hidden_store_coins.add(String(coin['id']));
                        }
                    }
                } else if (view == 'dies') {
                    // Add the types and the ids of all selected dies to the hidden dies set
                    for (const die of selected_nodes_dies || []) {
                        if (die['id']) {
                            // Use the pipe char to separate type and id
                            // The type is needed to create the stylesheet rule in the update_styles callback
                            hidden_store_dies.add(String(die['typ']) + '|' + String(die['id']));
                        }
                    }
                }
            } else if (trigger == 'show-only-selection-button') {
                // Differentiate between coin and die view
                if (view == 'coins') {

                    // Initially, add all coin ids from the graph store
                    var remove_coins = new Set(coin_graph['nodes'].map((node) => node['id']) || []);

                    for (const coin of selected_nodes_coins || []) {
                        // Remove the ids from all selected coins from the set
                        if (coin['id']) {
                            remove_coins.delete(String(coin['id']));
                        }
                    }

                    // remove_coins now holds all hidden coins
                    hidden_store_coins = remove_coins;

                } else if (view == 'dies') {
                
                    // Initially, add the concatenation of type and id for all dies from the graph store
                    var remove_dies = new Set(die_graph['nodes'].map((node) => String(node['typ']) + '|' + String(node['id'])) || []);
                    
                    for (const die of selected_nodes_dies || []) {
                        // For all selected dies, remove the concatenation type|id from the set
                        if (die['id']) {
                            remove_dies.delete(String(die['typ']) + '|' + String(die['id']));
                        }
                    }

                    // remove_dies now holds all hidden dies
                    hidden_store_dies = remove_dies;

                }
            }

            // Return the hidden coins and hidden dies as object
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
        """
        function(color_values_list, color_ids) {

            // Prepare an array for the color rules
            var color_rules = [];

            // Iterate through the color drop-downs
            for (let ix = 0; ix < color_ids.length; ++ix) {
                // Get color id and conditions for the drop-down
                var color_id = color_ids[ix]['index'];
                var conditions = color_values_list[ix] || [];
                // Iterate through all values (conditions) of the drop-down
                for (const condition of conditions) {
                    // Split attribute and value
                    const attribute = condition.split('=')[0] || undefined;
                    const value = condition.split('=')[1] || undefined;

                    if (attribute && value) {
                        // Create a new stylesheet rule as object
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
        """
        function(scale_weighted_edges, filtered_store, hidden, color_rules, edge_mode, view, graph_data_coins, graph_data_dies, front_column, back_column, front_url_column, back_url_column) {

            const trigger = dash_clientside.callback_context.triggered_id;

            if (!graph_data_coins) {
                return [dash_clientside.no_update, dash_clientside.no_update, dash_clientside.no_update];
            }
            
            // Restore the keys from the key map
            const key_map = graph_data_coins['graph']['key_map'];

            const front_key = key_map[front_column || 'front die'];
            const back_key = key_map[back_column || 'back die'];
            const front_url_key = key_map[front_url_column || 'front img'] ;
            const back_url_key = key_map[back_url_column || 'back img'] ;

            // Use sets for the filtered or hidden coins (sublinear membership tests)
            const filtered_coins = new Set(filtered_store);
            
            // Add the filtered coins to the hidden coins for simplicity
            const hidden_store_coins = new Set(hidden['coins']).union(filtered_coins);
            const hidden_store_dies = hidden['dies'];
            // Hidden dies are stored as concatenation type|id
            const hidden_store_dies_ids = new Set(hidden_store_dies.map((element) => element.split('|')[1]));

            // References to the graph stores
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

            // Preferred image for edge-mode both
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


            // Color rules can be added directly
            for (const color_rule of color_rules) {
                stylesheetCoins.push(color_rule);
            }    
            
            // Prepare a map for the die graph's new edge weights
            var edge_weights = new Map();
            var max_edge_weight = 0;

            // Apply the hidden_store_coins
            for (const coin of coin_graph_nodes) {
                if (hidden_store_coins.has(coin['id'])) {
                    // Coin is hidden
                    stylesheetCoins.push(
                        {'selector': 'node[id="' + coin['id'] + '"]', 'style': {'display': 'none'}}
                    );
                } else {
                    // Coin is visible
                    var key = coin[front_key] + "|" + coin[back_key];
                    // Increment the edge-weight
                    edge_weights.set(key, edge_weights.get(key) + 1 || 1);
                    // Update the max edge weight
                    max_edge_weight = edge_weights.get(key) > max_edge_weight ? edge_weights.get(key) : max_edge_weight;
                }

            }

            // Apply the hidden_store_dies
            for (const die of die_graph_nodes) {
                if (hidden_store_dies_ids.has(die['id'])) {
                    // Die is hidden
                    stylesheetDies.push(
                        {'selector': 'node[id="' + die['id'] + '"]', 'style': {'display': 'none'}}
                    );
                    // Hide all coins in the coin graph that are associated with the die
                    stylesheetCoins.push(
                        {'selector': 'node[' + die['typ'] + '="' + die['id'] + '"]', 'style': {'display': 'none'}}
                    );
                    
                } 
            }

            // Is scale edge weights enabled?
            if ((scale_weighted_edges || []).indexOf('on') != -1) {
                // Scale the weights using the max_edge_weight
                stylesheetDies.push({
                    'selector': 'edge',
                    'style': {
                        'width': 'mapData(weight, 0, ' + max_edge_weight + ', 1, 20)'
                    }
                })
            }
            
            // Prepare a new element list for the Cytoscape die graph
            var cy_die_graph = [];

            // Keep track of dies that are excluded during graph generation
            var skipped_dies = new Set();

            // Generate the new graph based on the graph store
            for (const node of die_graph_nodes) {
                // Create a deep copy of the node's attributes
                var obj_data = structuredClone(node);
                obj_data['label'] = obj_data['id']; // Cytoscape node label

                var coin_list = new Set();  // Coin list for the node-info-box
                
                // Generate the updated coin list
                for (const coin_id of node['coin_ids']) {
                    // Is the coin hidden?
                    if (!hidden_store_coins.has(coin_id)) {
                        // Coin is still part of the visualization
                        coin_list.add(coin_id);
                    }
                }

                obj_data['coin_ids'] = Array.from(coin_list);

                if (obj_data['coin_ids'].length != 0) {
                    // At least one associated coin is visualized
                    // Add the die to the new graph
                    cy_die_graph.push({'data': obj_data});
                } else {
                    // No associated coins in the coin graph
                    skipped_dies.add(obj_data['id']);
                }
            }

            // Add edges to the new die graph
            for (const link of graph_data_dies['links']) {
                // Create a deep copy of the edge's attributes
                var obj_data = structuredClone(link);

                const source = obj_data['source'];
                const target = obj_data['target'];
                
                // Graph is undirected, edges source -> target, target -> source are the same
                const edge_weight = (edge_weights.get(source + '|' + target) || 0) + (edge_weights.get(target + '|' + source) || 0) ;
                obj_data['weight'] = edge_weight
                
                // Should the edge be included?
                if (edge_weight > 0 && !skipped_dies.has(source) && !skipped_dies.has(target)) {
                    // Edge weight is not zero, source and target dies are visible
                    // Add the edge to the new graph
                    cy_die_graph.push({data: obj_data});
                }
            }

            return [stylesheetCoins, stylesheetDies, cy_die_graph];
        }

        """,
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
        """
        function(cy_die_elements, hidden_store, view, graph_data_coins, graph_data_dies, front_column, back_column, front_url_column, back_url_column, edge_mode) {
            
            if (!graph_data_coins || !graph_data_dies) {
                // Graph stores not initialized
                return dash_clientside.no_update;
            }

            // Restore the keys from the key map
            const key_map = graph_data_coins['graph']['key_map'];
        
            const front_key = key_map[front_column || 'front die'];
            const back_key = key_map[back_column || 'back die'];
            const front_url_key = key_map[front_url_column || 'front img'] ;
            const back_url_key = key_map[back_url_column || 'back img'] ;

            // Prepare the result array
            var stats_list = [];

            // Count the total coins and dies
            const total_coins = graph_data_coins['nodes'].length;
            const total_dies = graph_data_dies['nodes'].length;

            // Count the coins that are visible
            // The sum of the die graph's edge weights equals the number of coins
            const visible_coins = cy_die_elements.map(
                (element) => (element['data']['source'] || undefined) ? element['data']['weight'] : 0
            ).reduce((a, b) => (a + b), 0);

            // Count the dies that are visible
            const visible_dies = new Set(cy_die_elements.map(
                (element) => !(element['data']['source'] || undefined) ? element['data']['id'] : undefined
            )).difference(new Set(hidden_store['dies'].map((element) => (element.split('|')[1])))).size - 1 ;
            
            // Add the HTML elements to the result array
            stats_list.push({'props': {'children': 'Total coins: ' + String(total_coins)}, 'type': 'Li', 'namespace': 'dash_html_components'});
            stats_list.push({'props': {'children': 'Visible coins: ' + String(visible_coins)}, 'type': 'Li', 'namespace': 'dash_html_components'});
            stats_list.push({'props': {'children': 'Total dies: ' + String(total_dies)}, 'type': 'Li', 'namespace': 'dash_html_components'});
            stats_list.push({'props': {'children': 'Visible dies: ' + String(visible_dies)}, 'type': 'Li', 'namespace': 'dash_html_components'});

            // Embedd the result array in a Div
            return {'props': {'children': [{'props': {'children': stats_list, 'style': {'margin': 0, 'paddingLeft': '18px'}}, 'type': 'Ul', 'namespace': 'dash_html_components'}]}, 'type': 'Div', 'namespace': 'dash_html_components'};
        }
        """,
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
        """
        function(layout_choices, active_view, auto_layout_toggle) {

            const selected_layout = layout_choices[active_view];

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
        Input('layout-choices', 'data'),
        State('graph-view-selector', 'value'),
        State('auto-layout-toggle', 'value'),
        prevent_initial_call=True
    )


