// JavaScript to customize search placeholder text on mobile devices and fix breadcrumbs
(function() {
    console.log('Jazzmin Mobile JS loaded');
    
    function updateSearchPlaceholders() {
        // Check if we're on a mobile device (screen width <= 768px)
        if (window.innerWidth <= 768) {
            // Find ALL search inputs - more aggressive selectors
            var allSearchInputs = document.querySelectorAll(
                'input[type="text"][placeholder*="Search"], ' +
                'input[type="search"], ' +
                '.main-header input[type="text"], ' +
                '.navbar-search input, ' +
                'form[role="search"] input, ' +
                '#changelist-search input, ' +
                '.content-wrapper input[type="text"][placeholder*="Search"]'
            );
            
            allSearchInputs.forEach(function(input) {
                if (!input || input.type === 'hidden') return;
                
                var placeholder = input.getAttribute('placeholder') || '';
                var form = input.closest('form');
                var action = form ? form.getAttribute('action') || '' : '';
                var name = input.getAttribute('name') || '';
                var id = input.getAttribute('id') || '';
                var currentUrl = window.location.href.toLowerCase();
                
                // Determine which model this search is for
                var isStudent = currentUrl.includes('student') || 
                               action.toLowerCase().includes('student') || 
                               name.toLowerCase().includes('student') ||
                               id.toLowerCase().includes('student') ||
                               placeholder.toLowerCase().includes('student');
                
                var isAttendance = currentUrl.includes('attendance') || 
                                   action.toLowerCase().includes('attendance') || 
                                   name.toLowerCase().includes('attendance') ||
                                   id.toLowerCase().includes('attendance') ||
                                   placeholder.toLowerCase().includes('attendance');
                
                // Update placeholder
                if (isStudent) {
                    input.setAttribute('placeholder', 'Students');
                    console.log('Updated search placeholder to "Students"');
                } else if (isAttendance) {
                    input.setAttribute('placeholder', 'Attendance');
                    console.log('Updated search placeholder to "Attendance"');
                } else if (placeholder.toLowerCase().includes('search')) {
                    // For header search, check if it's the first or second search box
                    var headerSearches = document.querySelectorAll('.main-header form[role="search"] input[type="text"]');
                    if (headerSearches.length > 0) {
                        var index = Array.from(headerSearches).indexOf(input);
                        // First search is usually Students, second is Attendance
                        if (index === 0) {
                            input.setAttribute('placeholder', 'Students');
                        } else if (index === 1) {
                            input.setAttribute('placeholder', 'Attendance');
                        }
                    }
                }
            });
        }
    }
    
    function fixBreadcrumbs() {
        // Fix breadcrumbs to be side by side on mobile
        if (window.innerWidth <= 768) {
            console.log('Fixing breadcrumbs for mobile');
            var breadcrumbs = document.querySelectorAll(
                '.breadcrumb, ' +
                'ol.breadcrumb, ' +
                'ul.breadcrumb, ' +
                'nav[aria-label="breadcrumb"], ' +
                '.breadcrumbs, ' +
                '#content .breadcrumb, ' +
                '.content-wrapper .breadcrumb'
            );
            
            breadcrumbs.forEach(function(breadcrumb) {
                if (breadcrumb) {
                    console.log('Found breadcrumb, applying styles');
                    breadcrumb.style.display = 'flex';
                    breadcrumb.style.flexDirection = 'row';
                    breadcrumb.style.flexWrap = 'wrap';
                    breadcrumb.style.alignItems = 'center';
                    breadcrumb.style.gap = '8px';
                    breadcrumb.style.marginTop = '10px';
                    breadcrumb.style.marginBottom = '15px';
                    breadcrumb.style.padding = '0';
                    breadcrumb.style.listStyle = 'none';
                    
                    // Fix list items
                    var items = breadcrumb.querySelectorAll('li, .breadcrumb-item');
                    items.forEach(function(item, index) {
                        item.style.display = 'inline-block';
                        item.style.margin = '0';
                        item.style.padding = '0';
                        
                        // Remove separator before last item (Dashboard)
                        if (index === items.length - 1) {
                            item.style.paddingLeft = '0';
                            item.style.marginLeft = '0';
                            // Force remove any ::before content
                            item.setAttribute('data-before-removed', 'true');
                        }
                        
                        // Remove separator from second-to-last item (before Dashboard)
                        if (index === items.length - 2) {
                            // Remove the " > " separator before Dashboard
                            item.style.paddingRight = '0';
                            item.style.marginRight = '0';
                            item.setAttribute('data-after-removed', 'true');
                            // Also check for text nodes or spans with ">" and remove them
                            var nextSibling = item.nextSibling;
                            if (nextSibling && nextSibling.nodeType === 3) { // Text node
                                var text = nextSibling.textContent;
                                if (text && text.trim() === '>') {
                                    nextSibling.textContent = '';
                                }
                            }
                        } else if (index < items.length - 1) {
                            item.style.paddingRight = '15px';
                        }
                    });
                    
                    // Also remove any text nodes containing ">" before Dashboard
                    var allNodes = Array.from(breadcrumb.childNodes);
                    allNodes.forEach(function(node, index) {
                        if (node.nodeType === 3) { // Text node
                            var text = node.textContent;
                            if (text && (text.includes('>') || text.trim() === '>')) {
                                // Check if it's before the last item
                                var nextElement = node.nextSibling;
                                while (nextElement && nextElement.nodeType !== 1) {
                                    nextElement = nextElement.nextSibling;
                                }
                                if (nextElement && (nextElement.tagName === 'LI' || nextElement.classList.contains('breadcrumb-item'))) {
                                    var allItems = breadcrumb.querySelectorAll('li, .breadcrumb-item');
                                    var lastItem = allItems[allItems.length - 1];
                                    if (nextElement === lastItem) {
                                        node.textContent = node.textContent.replace(/>/g, '').trim();
                                        if (node.textContent.trim() === '') {
                                            node.remove();
                                        }
                                    }
                                }
                            }
                        }
                    });
                }
            });
        }
    }
    
    function runUpdates() {
        updateSearchPlaceholders();
        fixBreadcrumbs();
    }
    
    // Run on page load with multiple attempts
    function init() {
        runUpdates();
        setTimeout(runUpdates, 100);
        setTimeout(runUpdates, 500);
        setTimeout(runUpdates, 1000);
        setTimeout(runUpdates, 2000);
    }
    
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }
    
    // Run on window resize
    var resizeTimer;
    window.addEventListener('resize', function() {
        clearTimeout(resizeTimer);
        resizeTimer = setTimeout(runUpdates, 250);
    });
    
    // Also use MutationObserver to catch dynamically added elements
    if (window.MutationObserver) {
        var observer = new MutationObserver(function(mutations) {
            runUpdates();
        });
        
        observer.observe(document.body, {
            childList: true,
            subtree: true
        });
    }
})();

