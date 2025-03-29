({ highlightElements }) => {
    // === Constants ===
    const COLOR_POOL = [
        'red', 'blue', 'green', 'purple', 'orange',
        'pink', 'cyan', 'yellow', 'teal', 'brown'
    ];

    const TYPE_PREFIX_MAP = {
        '表头': '表头-'
        // '分页按钮': '分页按钮-'
    };

    const DATE_KEYWORDS = ['日期', '时间', '开始', '结束', '年', '月', '日'];

    // === Utility Functions ===
    function getOwnText(element) {
        /** Extracts direct text content from an element’s text nodes */
        if (!element) return '';
        return Array.from(element.childNodes ?? [])
            .filter(node => node.nodeType === Node.TEXT_NODE)
            .map(node => node.textContent.trim())
            .join(' ')
            .trim();
    }

    function getDeepText(element, depth = 0, maxDepth = 4) {
        /** Recursively extracts text content up to a max depth, excluding <i> tags */
        if (!element || depth >= maxDepth) return '';
        return Array.from(element.childNodes)
            .filter(node => node.nodeType === Node.TEXT_NODE ||
                            (node.nodeType === Node.ELEMENT_NODE && node.tagName.toLowerCase() !== 'i'))
            .map(node => node.nodeType === Node.TEXT_NODE
                ? node.textContent.trim()
                : getDeepText(node, depth + 1))
            .join(' ')
            .trim();
    }

    function getAttributes(element) {
        /** Converts an element’s attributes to a key-value object */
        if (!element?.attributes) return {};
        return Object.fromEntries(
            Array.from(element.attributes).map(attr => [attr.name, attr.value])
        );
    }

    // function isVisible(element) {
    //     /** Checks if an element is visible and not obscured */
    //     if (!element) return false;
    
    //     const style = window.getComputedStyle(element);
    //     const rect = element.getBoundingClientRect();
    
    //     if (style.display === 'none' || style.visibility === 'hidden' || rect.width <= 0 || rect.height <= 0) {
    //         return false;
    //     }
    
    //     const isElementBehind = rect.top < 0 || rect.left < 0 || rect.bottom > window.innerHeight || rect.right > window.innerWidth;
    //     if (isElementBehind) return false;
    
    //     const elementsUnder = document.elementsFromPoint(rect.left + window.scrollX, rect.top + window.scrollY);
    
    //     let continueCount = 0;
    //     const maxContinues = 3;
    
    //     for (let i = 0; i < elementsUnder.length; i++) {
    //         const el = elementsUnder[i];
    //         console.log(`Layer ${i}:`, el.tagName, el === element ? 'Target' : 'Not target', 'Continue count:', continueCount);
    
    //         if (el.tagName.toLowerCase() !== 'a' && element === el) {
    //             console.log('Visible: Target found (non-a)');
    //             return true; // 目标元素是非 <a>，可见
    //         } else if (el.tagName.toLowerCase() !== 'a' && element !== el) {
    //             continueCount++;
    //             console.log('Continue (non-a), count:', continueCount);
    //             if (continueCount > maxContinues) {
    //                 console.log('Exceeded max layers');
    //                 return false; // 非 <a> 遮挡超过 5 层
    //             }
    //             continue;
    //         } else if (el.tagName.toLowerCase() === 'a' && element !== el) {
    //             console.log('Continue (a), count unchanged');
    //             continue; // <a> 不计入遮挡层数
    //         } else if (el.tagName.toLowerCase() === 'a' && element === el) {
    //             console.log('Visible: Target found (a)');
    //             return true; // 目标元素是 <a>，可见
    //         }
    //     }
    // }

    function isOnTheVisible(element) {
        const rect = element.getBoundingClientRect();
        return rect.width > 0 && rect.height > 0;
    }
    
    function isCovered(element) {
        const rect = element.getBoundingClientRect();
        const centerX = rect.left + rect.width / 2;
        const centerY = rect.top + rect.height / 2;
        const topElement = document.elementFromPoint(centerX, centerY);
    
        // 如果 `topElement` 是 <td>，并且 `element` 在 `td` 内，则认为是可见的
        if (topElement && topElement.tagName === "TD" && topElement.contains(element)) {
            return false; // 不被覆盖（可见）
        }
    
        return topElement && !element.contains(topElement);
    }
    
    function isVisible(element) {
        return isOnTheVisible(element) && !isCovered(element);
    }
    

    function isEditable(element) {
        /** Determines if an element is editable */
        if (!element || window.getComputedStyle(element).opacity === '0') return false;
        if (element.contentEditable === 'true') return true;
        return (element.tagName === 'INPUT' || element.tagName === 'TEXTAREA') && !element.disabled && !element.readOnly;
    }

    function isNavigatable(element) {
        /** Checks if an element is a clickable link */
        const href = element.getAttribute('href');
        const style = window.getComputedStyle(element);
        return href && href !== '#' && style.pointerEvents !== 'none' && style.display !== 'none' && style.visibility !== 'hidden';
    }

    function isDateControl(element) {
        /** Identifies if an element is a date picker */
        const placeholder = element.getAttribute('placeholder') || '';
        const inputType = element.getAttribute('type') || '';
        const parentDiv = element.parentElement;
        return ['date', 'datetime', 'datetime-local'].includes(inputType) ||
               (DATE_KEYWORDS.some(k => placeholder.includes(k)) &&
                (parentDiv?.classList.contains('ant-picker-input') || parentDiv?.querySelector('svg')));
    }

    function isDisabled(element) {
        /** Checks if an element is disabled */
        return element.disabled || element.getAttribute('disabled') === 'true';
    }

    function applyTestIdAndHighlight(element, index, shouldHighlight) {
        /** Applies a unique data-test-id and optional highlight to an element */
        const dataTestId = `test-${Math.random().toString(36).slice(2, 10)}`;
        try {
            element.setAttribute('data-test-id', dataTestId);
            if (shouldHighlight) {
                const currentOpacity = window.getComputedStyle(element).opacity;
                if (currentOpacity === '0') {
                    element.style.opacity = '0.5';  // Make sure it's visible
                }
                element.style.outline = `2px solid ${COLOR_POOL[index % COLOR_POOL.length]}`;
                // element.style.display = 'block'; // 确保显示
                element.style.minHeight = '1px'; // 防止塌陷
                element.parentElement.style.overflow = 'visible'; // 避免裁剪
            }
        } catch (error) {
            console.warn(`Failed to apply data-test-id or highlight to ${element.tagName.toLowerCase()}: ${error.message}`);
        }
        return dataTestId;
    }
    // 后续修改一下，先使用js判断是否可以点击，再根据自定义规则去进行判断
    function isElementClickable(element, type) {
        const tagName = element.tagName.toLowerCase();
    
        // 检查 type 是否为 '标签' 或 '纯文本'
        if (['标签', '纯文本','toggle'].includes(type)) {
            return false;
        }
        if (['一级菜单', '二级菜单', '下拉框','点击下拉框'].includes(type)) {
            return true;
        }
    
        // 如果是 <a> 标签，检查 href 是否有效
        if (tagName === 'a' && type === '数据项') {
            return true;
        }

        if (tagName === 'a'){
            const href = element.getAttribute('href');
            if (!href || !href.trim()) {
                return false;
            }
        }
    
        // 检查元素是否被禁用
        if (isDisabled(element)) {
            return false;
        }
    
        // 如果是 <span> 标签，检查其内部的 <a> 标签是否禁用
        if (tagName === 'span' && element.querySelector('a')?.getAttribute('disabled')) {
            return false;
        }
        if (type === '下拉框选项') {
            return true;
        }
        if (type === '按钮'){
            return true;
        }
    
        return false;
    }

    // === Element Type Detection ===
    function detectElementType(element, attributes, classList, tableContext) {
        /** Determines the type of an element based on its properties */
        const tagName = element.tagName.toLowerCase();

        switch (tagName) {
            case 'div':
                if (attributes['data-menu-id'] || classList.includes('el-submenu__title') ) return '一级菜单'; // 加了个风控系统的
                if (classList.includes('ant-select-selector') && element.querySelector('input[type="search"]') && element.closest('li.ant-pagination-options') ) return '每页数据量';
                if (attributes['role'] === 'tab') return 'Tab标签页';
                if (classList.includes('ant-space-item') && !element.querySelector('button') && !element.querySelector('a')) return 'space';
                if (classList.includes('ant-select-item-option-content')) return '下拉框选项';
                if (classList.includes('rc-virtual-list')) return '下拉框滑框';
                break;
            case 'li':
                if (attributes['data-menu-id']|| (attributes['role']==='menuitem' && classList.includes('el-menu-item')) ) return '二级菜单'; // 加了个风控系统的
                if (attributes['tabindex'] && 
                    attributes['title'] !== '下一页' && 
                    attributes['title'] !== '上一页') {
                    return '分页按钮';
                }
                if (element.querySelector('button') && attributes['title'] !== '下一页' && 
                attributes['title'] !== '上一页') return '按钮';
                if (getOwnText(element)) return '分页总数';
                if (attributes['title']==='下一页') return '下一页';
                if (attributes['title']==='上一页') return '上一页';
                break;
            case 'span':
                if (classList.includes('ant-breadcrumb-link')) return 'Tab标签页';
                if (element.closest('a.item') && element.classList.contains('tit')) break;
                if (element.closest('td.ant-table-cell') && !element.querySelector('input[type=checkbox]')) break;
                if (element.closest('div.items-center')) break;
                if (element.parentElement?.tagName.toLowerCase() !== 'button' &&
                    getOwnText(element) &&
                    !element.closest('li[data-menu-id]') &&
                    !element.closest('li[data-submenu-id]') &&
                    !element.closest('label[ant-checkbox-wrapper]') && 
                    !element.closest('div.ant-select-selector')) return '纯文本';
                if (classList.includes('ant-picker-clear')) return '日期清空';
                // 新增： checkbox 
                if (classList.includes('ant-checkbox') && element.querySelector('input[type=checkbox]') && !element.closest('td')) return 'checkbox';
                if (element.querySelector('input[type=checkbox]')) {
                    const td = element.closest('td');
                    const columnIndex = Array.from(element.closest('tr.ant-table-row').children).indexOf(element.closest('td'));
                    const firstC = td.querySelector('input[type=checkbox]');
                    if (firstC){
                            tableContext.columnIndices[tableContext.currentTableId] = columnIndex + 1;
                        }
                    return '数据项-checkbox';
                }
                break;
            case 'label':
                if (classList.includes('ant-checkbox-wrapper') || classList.includes('ant-radio-button-wrapper')) return '按钮';
                if (classList.includes('ant-radio-wrapper')) return 'radio';
                return '标签';
            case 'input':
                if (isDateControl(element)) return '日期控件';
                if (attributes['type'] === 'search' && window.getComputedStyle(element).opacity !== '0.5' && window.getComputedStyle(element).opacity !== '0') return '下拉框';
                if (attributes['type'] === 'search' && (window.getComputedStyle(element).opacity === '0.5' || window.getComputedStyle(element).opacity === '0')) return '点击下拉框';
                // if (attributes['type'] === 'file') return '导入'; 这个没有占位符和直接文本 和button是同级的
                const td = element.closest('td');
				if (td) {
					const tr = td.closest('tr.ant-table-row');
					if (tr && attributes['type'] !== 'checkbox') { // 新增
						const columnIndex = Array.from(tr.children).indexOf(td);
						console.log('columnIndex:', columnIndex);
						tableContext.columnIndices[tableContext.currentTableId] = columnIndex + 1;
						return '数据项-输入框';
						}
					}
                if (attributes['type'] === 'text' && element.closest('div.ant-pagination-options-quick-jumper')) return '页面跳转输入框';
                if (attributes['type'] !== 'search' && attributes['type'] !== 'file' && !td ) return '输入框';
                break;
            case 'textarea':
                return 'textarea';
            case 'button':
                const prevSibling = element.previousElementSibling;
                if (prevSibling && 
                    prevSibling.tagName.toLowerCase() === 'input' && 
                    prevSibling.getAttribute('type') === 'file') {
                    return '上传';
                } 
                if (attributes['aria-label']==="Close") {return '关闭按钮';}
                return '按钮';
                // break;
            case 'a':
                if (classList.includes('toggle-icon')) return 'toggle';
                if (element.closest('td')) {
                    const td = element.closest('td');
                    const columnIndex = Array.from(element.closest('tr.ant-table-row').children).indexOf(element.closest('td'));
                    // 找到 <td> 内的第一个 <a> 元素
                    const firstA = td.querySelector('a');
                     // 检查当前 element 是否是第一个 <a>
                    if (firstA && element === firstA){
                            tableContext.columnIndices[tableContext.currentTableId] = columnIndex + 1;
                        } // 新增： 同一单元格内多链接的支持
                    return '数据项-链接';
                }
                if (element.parentElement?.tagName.toLowerCase() !== 'li' && !attributes['disabled']  && attributes['target']==="_blank"  && attributes['href']) return 'popup'; 
                if (element.parentElement?.tagName.toLowerCase() !== 'li' && !attributes['disabled']) return '链接';
                break;
            case 'table':
                tableContext.currentTableId = `table-${Math.random().toString(36).slice(2, 10)}`;
                tableContext.columnIndices[tableContext.currentTableId] = 0;
                tableContext.rowIndices[tableContext.currentTableId] = 0;
                return '表格';
            case 'th':
                const columnIndex = Array.from(element.parentElement.children).indexOf(element);
                tableContext.columnIndices[tableContext.currentTableId] = columnIndex + 1;
                return '表头';
            case 'td':
                if (!element.querySelector('a') && element.closest('table') && !element.querySelector('input')  &&// 新增
                    (element.closest('tr').getAttribute('aria-hidden') !== 'true' || !element.closest('tr').hasAttribute('aria-hidden'))) {
                    const colIndex = Array.from(element.parentElement.children).indexOf(element);
                    tableContext.columnIndices[tableContext.currentTableId] = colIndex + 1;
                    return '数据项';
                }
                break;
            case 'tr':
                const rowIndex = Array.from(element.parentElement.children).indexOf(element);
                tableContext.rowIndices[tableContext.currentTableId] = rowIndex + 1;
                break; // 新增
            case 'checkbox':
                return 'checkbox'; 
            case 'p':
                if (getOwnText(element)) return '纯文本';
                break;
        }
        return null;
    }

    // === Text Determination ===
    function determineElementText(element, type, attributes, textContent) {
        /** Determines the appropriate text for an element based on its type */
        if (['日期控件', '输入框','textarea'].includes(type)) {
            const formItem = element.closest('.ant-form-item');
            const label = formItem?.querySelector('.ant-form-item-label label');
            const labelText = getOwnText(label);
            const labelname = labelText === '备注（选填）' ? '备注' : labelText; // 新增备注（选填）等文本处理
            return label ? `${labelname}-${attributes['placeholder'] || ''}`.trim() : attributes['placeholder'] || null;
        }
        if (type === '下拉框') {
            const formItem = element.closest('.ant-form-item');
            const selector = element.closest('.ant-select-selector');
            const placeholder = selector?.querySelector('.ant-select-selection-placeholder');
            let label = formItem?.querySelector('.ant-form-item-label label'); 
            // 如果本身没有 label 就看下 const spaceItem = element.closest('.ant-space'); 有就找到下面第一个label , 有就重新赋值 label ,没有就算了
            // 如果本身没有 label，就从 .ant-space 中找第一个 label
            if (!label) {
                const spaceItem = element.closest('.ant-space');
                if (spaceItem) {
                    const newLabel = spaceItem.querySelector('.ant-space-item .ant-form-item-label label');
                    if (newLabel) label = newLabel; // 重新赋值 label
                }
               // 如果仍然没有 label，从 .ant-col 的同级前一个元素中找 label
                if (!label) {
                    const colParent = element.closest('.ant-form-item')?.closest('.ant-col');
                    if (colParent) {
                        const previousSibling = colParent.previousElementSibling; // .ant-col 的同级前一个元素
                        if (previousSibling) {
                            const newLabel = previousSibling.querySelector('.ant-form-item-label label');
                            if (newLabel) {
                                label = newLabel; // 重新赋值 label
                            }
                        }
                    }
                }
            }
            const labelText = getOwnText(label);
            const placeholderText = getOwnText(placeholder);
            // 如果 placeholderText 存在且非空，组合 label 和 placeholder，否则只返回 label 或 null
            if (placeholderText) {
                return labelText ? `${labelText}-${placeholderText}`.trim() : placeholderText;
            } else {
                return labelText || null;
            }
        }
        if (type === '点击下拉框') {
            const formItem = element.closest('.ant-form-item');
            const selector = element.closest('.ant-select-selector');
            const placeholder = selector?.querySelector('.ant-select-selection-placeholder');
            let label = formItem?.querySelector('.ant-form-item-label label'); 
            // 如果本身没有 label 就看下 const spaceItem = element.closest('.ant-space'); 有就找到下面第一个label , 有就重新赋值 label ,没有就算了
            // 如果本身没有 label，就从 .ant-space 中找第一个 label
            if (!label) {
                const spaceItem = element.closest('.ant-space');
                if (spaceItem) {
                    const newLabel = spaceItem.querySelector('.ant-space-item .ant-form-item-label label');
                    if (newLabel) label = newLabel; // 重新赋值 label
                }
               // 如果仍然没有 label，从 .ant-col 的同级前一个元素中找 label
                if (!label) {
                    const colParent = element.closest('.ant-form-item')?.closest('.ant-col');
                    if (colParent) {
                        const previousSibling = colParent.previousElementSibling; // .ant-col 的同级前一个元素
                        if (previousSibling) {
                            const newLabel = previousSibling.querySelector('.ant-form-item-label label');
                            if (newLabel) {
                                label = newLabel; // 重新赋值 label
                            }
                        }
                    }
                }
            }
            const labelText = getOwnText(label);
            const placeholderText = getOwnText(placeholder);
            // 如果 placeholderText 存在且非空，组合 label 和 placeholder，否则只返回 label 或 null
            if (placeholderText) {
                return labelText ? `${labelText}-${placeholderText}`.trim() : placeholderText;
            } else {
                return labelText || null;
            }
        }
        if (type === 'space') {
            const tooltip = element.querySelector('.ant-tooltip-inner');
            return getOwnText(tooltip) || null;
        }
        // if (type === '下拉框选项') {
        //     let formItem = element.closest('.ant-form-item');
        //         if (!formItem) {
        //             console.warn("No .ant-select found for element:", element);
        //             optionText = element.closest('.rc-virtual-list-holder');
        //             if (!optionText) { // 有的下拉框选项出现在文档的最上面了
        //                 console.warn("No .rc-virtual-list-holder found for element:", element);
        //                 return;
        //             }
        //             text = `${getOwnText(optionText)}`.trim();
                    
        //         }
        //         else {
        //             const label = formItem?.querySelector('.ant-form-item-label label');

        //             // 获取 label 文字
        //             const labelText = label ? getOwnText(label) : '';

        //             const selector = element.closest('.ant-select');
        //             const placeholder = selector?.querySelector('.ant-select-selection-placeholder');

        //             // 获取选项的文本
        //             const optionText = element ? getOwnText(element) : '';
        //             text = `${labelText}-${getOwnText(placeholder)}-${optionText}`.trim();
        //             return text;
        //         }
        // }
        if (type === '日期清空') {
            let formItem = element.closest('.ant-form-item');
            const label = formItem?.querySelector('.ant-form-item-label label');
            const labelText = label ? getOwnText(label) : '';
            return `${labelText}-日期清空`};
        if (type === 'radio') {
            const formItem = element.closest('.ant-form-item');
            if (!formItem) return null;
            const label = formItem.querySelector('.ant-form-item-required');
            const labelText = label ? getOwnText(label) : '';
            if (!labelText) {return `${getDeepText(element)}`.trim();} 
            else { return `${labelText}-${getDeepText(element)}`.trim();}
        }
        if (type === '上一页') return '上一页';
        if (type === '下一页') return '下一页';
        if (type === '每页数据量') return '每页数据量';
        if (type === '二级菜单') return (getOwnText(element)|| textContent).replace(/\b\d+\d*\b/g, '').trim();
        if (type === '表格') return null;
        if (type === '关闭按钮') return '关闭';
        if (type === '按钮' && getDeepText(element)==='关闭') return '取消';
        if (type === '页面跳转输入框') return '页面跳转';
        if (['数据项', '数据项-链接', '数据项-输入框'].includes(type)  ) { // 新增
			const tagName = element.tagName.toLowerCase();
			if (tagName === 'input') {
				return getOwnText(element) || element.getAttribute('placeholder') || element.value ||'';
			} else if (tagName === 'a') {
				return getOwnText(element) || '';
			}
		}
        if (type === '数据项-checkbox') {
            return 'checkbox';
        }// 新增
        // 新增
        if (type === '表头') {
            if (element.querySelector('input[type=checkbox]')) {return 'checkbox';}
            else { return getOwnText(element) || textContent || null;}
        }
        return getOwnText(element) || textContent || null;
    }

    // === Traversal Logic ===
    // 新增- 修改表格不自增行问题  修改上下页问题  修改表格内链接问题
    function traverseElements(root, result, indexRef, shouldHighlight) {
        /** Traverses DOM elements and builds a structured result array */
        const tableContext = { columnIndices: {}, rowIndices: {}, currentTableId: null };
        const elements = root.getElementsByTagName('*');

        for (const element of elements) {
            const subtype = []; // 定义 subtype 数组
            const tagName = element.tagName.toLowerCase();
            const classList = Array.from(element.classList);
            const attributes = getAttributes(element);
            let type = detectElementType(element, attributes, classList, tableContext);
            if (!type) continue;

            const inIframe = !!element.ownerDocument.defaultView.frameElement;
            const iframeId = inIframe ? element.ownerDocument.defaultView.frameElement.id : null;
            const textContent = getDeepText(element) || null;

            let text = determineElementText(element, type, attributes, textContent);
            if (!text && type !== '表格') continue;

            if (type ==='分页按钮'){
                text = `第${text}页`;
                if (text === '第•••页') {
                    title = attributes['title'];
                    text = `${title}`;
                }
            };

            if (TYPE_PREFIX_MAP[type]) {
                text = `${TYPE_PREFIX_MAP[type]}${text}`;
            } ;

            const isClickable = isElementClickable(element,type);

            const dataTestId = applyTestIdAndHighlight(element, indexRef[0], shouldHighlight);

            let parentId = element.parentElement?.getAttribute('data-test-id') || null;
            if (tagName === 'li' && attributes['role'] === 'menuitem') {
                const parentDiv = element.closest('ul')?.previousElementSibling;
                if (parentDiv?.tagName.toLowerCase() === 'div') {
                    const parentDataTestId = parentDiv.getAttribute('data-test-id') || `auto-parent-${indexRef[0]}`;
                    parentId = result.find(item => item.dataTestId === parentDataTestId)?.meta.index || parentDataTestId;
                    if (!parentDiv.getAttribute('data-test-id')) parentDiv.setAttribute('data-test-id', parentDataTestId);
                }
            }

            const columnIndex = ['表头', '数据项','数据项-链接', '数据项-输入框', '数据项-checkbox'].includes(type) && tableContext.currentTableId
                ? tableContext.columnIndices[tableContext.currentTableId]
                : null; // 新增
            
            const rowIndex = ['数据项','数据项-链接', '数据项-输入框', '数据项-checkbox'].includes(type) && tableContext.currentTableId
                ? tableContext.rowIndices[tableContext.currentTableId] - 1
                : null;// 新增

            if (['数据项-链接', '数据项-输入框', '数据项-checkbox'].includes(type)) {
                if (type === '数据项-输入框')  { subtype.push('输入框') ;  type = '数据项';}
                else if (type === '数据项-链接') {subtype.push('链接');type = '数据项';}
                else if (type === '数据项-checkbox') {subtype.push('checkbox');type = '数据项';}
                else subtype.push('');
            }

            if (['页面跳转输入框'].includes(type)) {
                type = '输入框';
                subtype.push('页面跳转')
            }

            // const additional_visible = element.closest('td') && element.tagName === 'A' ? true : false;

            // // Check if element is an <input> inside a <span> with specific class and overflow
            // const spanAncestor = element.closest('div.ant-modal-content');
            // const additional_visible_2 = spanAncestor  && 
            //                             window.getComputedStyle(spanAncestor).overflow === 'visible' && 
            //                             (element.tagName === 'INPUT'|| element.tagName === 'SPAN' ) ? true : false;

            result.push({
                tagName,
                className: classList,
                type,
                subtype,
                text,
                textContent: text ? null : textContent,
                dataTestId,
                readonly: element.hasAttribute('readonly'),
                iframe: inIframe,
                state: {
                    isVisible: isVisible(element),
                    isClickable,
                    isEditable: isEditable(element),
                    isNavigatable: isNavigatable(element)
                },
                context: {
                    iframeId,
                    parentId,
                    ...(tableContext.currentTableId ? { tableId: tableContext.currentTableId } : {}),
                    ...(columnIndex !== null ? { columnIndex } : {}),
                    ...(rowIndex !== null ? { rowIndex } : {})
                },
                meta: {
                    index: indexRef[0]++,
                    timestamp: new Date().toISOString()
                }
            });

            if (element.shadowRoot) {
                traverseElements(element.shadowRoot, result, indexRef, shouldHighlight);
            }
        }

        const iframes = root.getElementsByTagName('iframe');
        for (const iframe of iframes) {
            try {
                if (iframe.contentDocument) {
                    traverseElements(iframe.contentDocument, result, indexRef, shouldHighlight);
                }
            } catch (error) {
                console.warn(`Cannot access iframe content: ${error.message}`);
            }
        }
    }

    // === Main Execution ===
    document.querySelectorAll('[data-test-id]').forEach(elem => elem.removeAttribute('data-test-id'));

    const result = [];
    const indexRef = [0];
    traverseElements(document, result, indexRef, highlightElements);

    return result;
};