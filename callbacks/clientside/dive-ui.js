window.dash_clientside = Object.assign({}, window.dash_clientside, {
    dive_ui: {


        /*
        remember_layout_choice(selected, active_view, choices):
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
        */
        remember_layout_choice: function(selected, active_view, choices) {
            if (choices[active_view] == selected) {
                // Selected layout did not change
                return dash_clientside.no_update;
            }
            // Update layout-choices
            choices = choices || new Object({});
            choices[active_view] = selected;
            return choices
        },


        /*
        sync_dropdown_to_view(active_view, choices):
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
        */
        sync_dropdown_to_view: function(active_view, choices) {

            const options_coin = [
                {'label': 'dagre', 'value': 'dagre'},
                {'label': 'klay', 'value': 'klay'},
            ];

            const options_die = [
                {'label': 'dagre', 'value': 'dagre'},
                {'label': 'klay', 'value': 'klay'},
                {'label': 'breadthfirst', 'value': 'breadthfirst'},
            ];
        
            return [(choices || new Object({}))[active_view] || 'dagre', active_view == 'coins' ? options_coin : options_die];
        },


        /*
        add_custom_color(n_clicks, color_input, color_list):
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
        */
        add_custom_color: function(n_clicks, color_input, color_list) {
            color_list = color_list || [];
            if (!color_input || color_list.indexOf(color_input) != -1) {
                // No input or value already added
                return color_list;
            } else {
                // Add the new color to the color_list
                return (color_list.concat(color_input));
            }
        },
        

        /*
        render_custom_color_dropdowns(colors, coins_data, dies_data, view, options):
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
        */
        render_custom_color_dropdowns: function(colors, coins_data, dies_data, view, options) {
            // Abort the execution when no custom colors are set or the die view is active
            if (!colors || view != 'coins') {
                return [];
            }
            var dropdownList = [];  // Used to collect the containers for the drop-down menus
            for (const color of colors) {
                // Generate a container with label and drop-down for the current color
                dropdownList.push({
                    'type': 'Div', 
                    'namespace': 'dash_html_components', 
                    'style' : {'marginBottom': '10px'},  
                    'props': {
                        'children': [
                            {
                                'type': 'Label', 
                                'namespace': 'dash_html_components',
                                'props': {'children': color + ':'}
                            }, 
                            {
                                'type': 'Dropdown', 
                                'namespace': 'dash_core_components',
                                'props': {
                                    'options': options, 
                                    'multi': true, 
                                    'searchable': true, 
                                    'id': {'type': 'color-dropdown', 'index': color}
                                }
                            }
                        ]
                    } 
                })
                
            }

            return dropdownList;
        },


        /*
        lightbox(coin_data, die_data, close_clicks, edge_mode):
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
        */
        lightbox: function(coin_data, die_data, close_clicks, edge_mode) {
            
            const trigger = dash_clientside.callback_context.triggered_id;

            if (trigger == 'lightbox-close') {
                return [new Object({'display': 'none'}), []];
            }

            // Only reached when the lightbox should be opened

            var url = undefined;    // Only relevant when a single image should be displayed

            // Define the base stylesheet for the lightbox
            var base_style = new Object({
                'position': 'fixed', 
                'inset': 0,
                'background': 'rgba(0,0,0,0.6)',
                'zIndex': 9999, 
                'justifyContent': 'center', 
                'alignItems': 'center',
                'padding': '24px', 
                'display': 'none'
            });

            // Choose the correct data according to the edge-mode
            const data = (trigger == 'cy-coins') ? coin_data : die_data;

            if (!data) {
                // tapNodeData is empty
                return [new Object({'display': 'none'}), []];
            }

            if (data['bg_die'] != undefined) {
                // Die node
                url = data['bg_die'];
            } else if (edge_mode == 'front' || edge_mode == 'back') {
                // Coin node, edge mode not both
                url = data['bg_' + edge_mode];
            } else {
                // Coin node, edge mode both
                const url_front = data['bg_front'];
                const url_back = data['bg_back'];

                if (url_front && url_back) {
                    // Generate structure with both images for the frontend
                    const children = [{
                        'props': {
                            'children': [
                                {
                                    'props': {
                                        'key': String(crypto.randomUUID()), 
                                        'src': url_front, 
                                        'style': {'maxWidth': '45vw', 'maxHeight': '90vh', 'objectFit': 'contain'}
                                    }, 
                                    'type': 'Img', 
                                    'namespace': 'dash_html_components'
                                }, 
                                {
                                    'props': {
                                        'key': String(crypto.randomUUID()), 
                                        'src': url_back, 
                                        'style': {'maxWidth': '45vw', 'maxHeight': '90vh', 'objectFit': 'contain'}
                                    }, 
                                    'type': 'Img', 
                                    'namespace': 'dash_html_components'
                                }
                            ]
                        }, 
                        'type': 'Div', 
                        'namespace': 'dash_html_components'
                    }];

                    base_style['display'] = 'flex';
                    return [base_style, children]
                } else if (url_front) {
                    // Fallback: Only front available
                    url = url_front;
                } else if (url_back) {
                    // Fallback: Only back available
                    url = url_back;
                } else {
                    // Last option: No image available. Keep lightbox hidden
                    return [{'display' : 'none'}, []];
                }
            }

            if (!url) {
                // Final checkpoint: Keep lightbox hidden, if no image available
                return [{'display' : 'none'}, []];
            }

            // Generate structure with one image for the frontend
            const children = [{
                'props': {
                    'children': [{
                            'props': {
                                'key': String(crypto.randomUUID()), 
                                'src': url, 
                                'style': {'maxWidth': '45vw', 'maxHeight': '90vh', 'objectFit': 'contain'}}, 
                            'type': 'Img', 
                            'namespace': 'dash_html_components'}]}, 
                'type': 'Div', 
                'namespace': 'dash_html_components'
            }];

            base_style['display'] = 'flex';
            return [base_style, children];

        },


        /*
        display_node_data(data_coin, data_die):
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
        */
        display_node_data: function(data_coin, data_die) {
        
            const trigger = dash_clientside.callback_context.triggered_id;
            // Prepare variable for coin / die data
            var data = undefined;
            
            // Depending on the context, load the mouseOverNodeData
            if (trigger == 'cy-dies') {
                data = data_die;
            } else if (trigger == 'cy-coins') {
                data = data_coin;
            } else {
                data = data_die || data_coin;
            }

            if (!data) {
                // Fallback: No data available
                return 'Hover over a node to see details';
            }

            const label = data['label'];
            
            // Set of attributes that are not included in the info box
            const skip_keys = new Set(['id', 'label', 'bg_front', 'bg_back', 'bg_split', 'timeStamp', 'bg_die', 'coin_ids_string']);

            // Prepare array with node info lines
            var items = [];

            for (const key of Object.keys(data)) {
                // Should the attribute (key) be included in node info box?
                if (!skip_keys.has(key)) {
                    // If attribute value is an array, use the stringified version instead
                    const value = Array.isArray(data[key]) ? data[key].toString() : data[key];
                    // Add the html struct with the key/value pair to the items array
                    items.push({
                        'props': {
                            'children': [{
                                'props': {'children': key + ': '}, 
                                'type': 'Strong', 
                                'namespace': 'dash_html_components'
                            }, 
                                value
                            ]}, 
                        'type': 'Li', 
                        'namespace': 'dash_html_components'
                    });
                }
            }
            
            // Return the label and the items array in its own div
            return {
                'props': {
                    'children': [{
                        'props': {'children': label}, 
                        'type': 'H4', 
                        'namespace': 'dash_html_components'
                    }, 
                    {
                        'props': {
                            'children': items, 
                            'style': {'margin': 0, 'paddingLeft': '18px'}}, 
                            'type': 'Ul', 
                            'namespace': 'dash_html_components'}
                    ]}, 
                    'type': 'Div', 
                    'namespace': 'dash_html_components'
            };

        },

    
        /*
        toggle_reset_selection_button(hidden_store):
        Enable or disable the reset-selection button.

        Parameters
        ----------
        hidden_store : JS object or None
            Stored hidden coin and die information.

        Returns
        -------
        bool
            True if reset-selection button should be disabled, else False.
        */
        toggle_reset_selection_button: function(hidden_store) {
            if (!hidden_store) {
                // Hidden store not initialized
                return true;
            }

            if (hidden_store['coins'].length || hidden_store['dies'].length) {
                // At least one node is hidden, enable the button
                return false;
            }

            // No element is hidden, disable the button
            return true;

        },


        /*
        export_png(n_clicks, view):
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
        */
        export_png: function(n_clicks, view) {
            
            // Options for the export
            const obj_options = new Object({          
                'full': false,
                'scale': 4,
                'bg': 'white'
            });
            
            if (view == 'dies') {
                // Export the die view
                return [dash_clientside.no_update, new Object({
                    'type': 'png',
                    'action': 'download',
                    'filename': 'diesgraph_view',
                    'options': obj_options
                })];
            } else {
                // Export the coin view
                return [new Object({
                    'type': 'png',
                    'action': 'download',
                    'filename': 'coingraph_view',
                    'options': obj_options
                }), dash_clientside.no_update];
            }
        },


        /*
        set_auto_layout(toggle_value):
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
        */
        set_auto_layout: function(toggle_value) {
            const enable_auto_layout = (toggle_value || []).indexOf('on') != -1;
            return [enable_auto_layout, enable_auto_layout];
        },


        /*
        close_start_app_overlay(upload_data, upload_new_csv_clicks, test_dive_clicks, start_app_overlay_close_btn):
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
        */
        close_start_app_overlay: function(load_data_btn, upload_new_csv_clicks, test_dive_clicks, start_app_overlay_close_btn) {
            const trigger = dash_clientside.callback_context.triggered_id;

            if (trigger == 'upload-new-csv') {
                // User wants to upload new data
                return new Object({
                    'position': 'fixed',
                    'inset': 0,
                    'backgroundColor': 'rgba(0,0,0,0.6)',
                    'zIndex': 10000,
                    'display': 'flex',
                    'justifyContent': 'center',
                    'alignItems': 'center',
                    'padding': '24px'                   
                });
            } else if (trigger == 'load-data-button' && (load_data_btn || 0) 
                        || trigger == 'start-app-overlay-close-btn' && (start_app_overlay_close_btn || 0) 
                        || trigger == 'test-dive-button'&& (test_dive_clicks || 0)) {
                // Button close or button test was clicked or data was uploaded
                return new Object({'display': 'none'});
            } else {
                return dash_clientside.no_update;
            }
        },


        /*
        handle_about_overlay(about_btn, about_close_btn):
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
        */
        handle_about_overlay: function(about_btn, about_close_btn) {
            const trigger = dash_clientside.callback_context.triggered_id;

            if (trigger == 'about-btn') {
                // Open about overlay
                return new Object({
                    'position': 'fixed',
                    'inset': 0,
                    'backgroundColor': 'rgba(0,0,0,0.6)',
                    'zIndex': 10000,
                    'display': 'flex',
                    'justifyContent': 'center',
                    'alignItems': 'center',
                    'padding': '24px'
                });
            } else {
                // Close about overlay
                return new Object({"display": "none"});
            }
        },


        /*
        render_upload(upload_signal):
        Renders new upload component on upload

        Parameters
        ----------
        upload_signal : int
            Changes on csv upload

        Returns
        -------
        JS object
            Dash Upload component rendered inside the upload container.
        */
        render_upload: function(upload_signal) {
            // Generate the dash upload component
            return {
                'props': {
                    'children': [{
                        'props': {
                            'children': {
                                'props': {
                                    'children': 'Choose CSV', 
                                    'style': {'margin': '10px'}
                                }, 
                                'type': 'Button', 
                                'namespace': 'dash_html_components'
                            }, 
                            'id': 'upload-data', 
                            'multiple': false
                        }, 
                        'type': 'Upload', 
                        'namespace': 'dash_core_components'
                    }, 
                    {
                        'props': {
                            'children': 'Load...', 
                            'id': 'load-data-button', 
                            'n_clicks': 0, 
                            'disabled': true, 
                            'style': {'margin': '10px'}
                        }, 
                        'type': 'Button', 
                        'namespace': 'dash_html_components'
                    }, 
                    {
                        'props': {
                            'children': 'Test DiVE', 
                            'id': 'test-dive-button', 
                            'n_clicks': 0, 
                            'style': {'margin': '10px'}
                        }, 
                        'type': 'Button', 
                        'namespace': 'dash_html_components'
                    }], 
                    'style': {
                        'display': 'flex', 
                        'justifyContent': 'center', 
                        'alignItems': 'center'
                    }
                }, 
                'type': 'Div', 
                'namespace': 'dash_html_components'
            };
        }


    }

});