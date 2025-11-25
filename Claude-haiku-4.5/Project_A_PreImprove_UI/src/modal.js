/**
 * Pre-Improvement Modal Logic
 * Demonstrates the BROKEN implementation with eager loading and poor UX
 */

class TaskModalPre {
    constructor() {
        this.modal = document.getElementById('taskModal');
        this.createTaskBtn = document.getElementById('createTaskBtn');
        this.closeModalBtn = document.getElementById('closeModalBtn');
        this.cancelBtn = document.getElementById('cancelBtn');
        this.submitBtn = document.getElementById('submitBtn');
        this.loadingIndicator = document.getElementById('loadingIndicator');
        this.statusMessage = document.getElementById('statusMessage');
        
        this.tasks = [];
        this.simulatedNetworkLatency = 50;
        
        this.initEventListeners();
    }

    initEventListeners() {
        this.createTaskBtn.addEventListener('click', () => this.openModal());
        this.closeModalBtn.addEventListener('click', () => this.closeModal());
        this.cancelBtn.addEventListener('click', () => this.closeModal());
        this.submitBtn.addEventListener('click', () => this.submitTask());
    }

    /**
     * PROBLEM: Eager loading of ALL data happens here
     * This blocks the modal from opening quickly
     */
    async openModal() {
        // Measure modal open time
        const openStartTime = performance.now();
        window.modalOpenStartTime = openStartTime;
        
        this.modal.style.display = 'flex';
        this.loadingIndicator.style.display = 'flex';

        try {
            // Simulate loading all heavy data at once
            console.log('[PRE] Opening modal and loading ALL data eagerly...');
            
            await Promise.all([
                this.loadTags(),
                this.loadMembers(),
                this.loadAttachments()
            ]);

            this.loadingIndicator.style.display = 'none';
            
            const openEndTime = performance.now();
            const openTime = openEndTime - openStartTime;
            
            // Record timing
            window.modalOpenTime = openTime;
            console.log(`[PRE] Modal fully loaded in ${openTime.toFixed(2)}ms`);
            
            // Measure time to title visibility
            this.measureFirstFieldVisibility();
            
        } catch (error) {
            console.error('Error loading modal data:', error);
            this.showError('Failed to load modal data');
            this.loadingIndicator.style.display = 'none';
        }
    }

    /**
     * PROBLEM: Load 500+ tags eagerly (simulated)
     */
    async loadTags() {
        return new Promise((resolve) => {
            // Simulate network delay
            setTimeout(() => {
                const tagSelect = document.getElementById('tagSelect');
                tagSelect.innerHTML = '';
                
                // Generate 500 mock tags
                const tags = [];
                for (let i = 0; i < 500; i++) {
                    tags.push({
                        id: `tag_${i}`,
                        name: `Tag ${i + 1}`
                    });
                }
                
                // Add to DOM (blocks rendering)
                tags.forEach(tag => {
                    const option = document.createElement('option');
                    option.value = tag.id;
                    option.textContent = tag.name;
                    tagSelect.appendChild(option);
                });
                
                console.log('[PRE] Tags loaded (500 items)');
                resolve();
            }, this.simulatedNetworkLatency);
        });
    }

    /**
     * PROBLEM: Load 100+ members eagerly
     */
    async loadMembers() {
        return new Promise((resolve) => {
            setTimeout(() => {
                const memberSelect = document.getElementById('memberSelect');
                memberSelect.innerHTML = '';
                
                // Generate 100 mock members
                const members = [];
                const domains = ['@example.com', '@company.com', '@team.io'];
                
                for (let i = 0; i < 100; i++) {
                    const domain = domains[i % domains.length];
                    members.push({
                        id: `user_${i}`,
                        email: `user${i}${domain}`,
                        name: `User ${i + 1}`
                    });
                }
                
                // Add to DOM
                members.forEach(member => {
                    const option = document.createElement('option');
                    option.value = member.id;
                    option.textContent = member.email;
                    memberSelect.appendChild(option);
                });
                
                console.log('[PRE] Members loaded (100 items)');
                resolve();
            }, this.simulatedNetworkLatency);
        });
    }

    /**
     * PROBLEM: Load 50+ attachments eagerly
     */
    async loadAttachments() {
        return new Promise((resolve) => {
            setTimeout(() => {
                const attachmentDiv = document.getElementById('attachmentSelect');
                attachmentDiv.innerHTML = '';
                
                // Generate 50 mock attachments
                const attachments = [];
                const types = ['pdf', 'doc', 'jpg', 'mp4', 'xlsx'];
                
                for (let i = 0; i < 50; i++) {
                    const type = types[i % types.length];
                    const size = Math.floor(Math.random() * 50) + 1;
                    
                    attachments.push({
                        id: `att_${i}`,
                        name: `document_${i}.${type}`,
                        size: size
                    });
                }
                
                // Add to DOM
                attachments.forEach(att => {
                    const item = document.createElement('div');
                    item.className = 'attachment-item';
                    item.innerHTML = `
                        <span class="attachment-item-name">
                            <input type="checkbox" value="${att.id}" aria-label="Select ${att.name}">
                            ${att.name}
                        </span>
                        <span class="attachment-item-size">${att.size} MB</span>
                    `;
                    attachmentDiv.appendChild(item);
                });
                
                console.log('[PRE] Attachments loaded (50 items)');
                resolve();
            }, this.simulatedNetworkLatency);
        });
    }

    /**
     * Measure time until important fields are visible
     */
    measureFirstFieldVisibility() {
        const titleInput = document.getElementById('taskTitle');
        const dueDateInput = document.getElementById('taskDueDate');
        const modalBody = document.querySelector('.modal-body');
        
        // Check if title is visible without scroll
        const titleRect = titleInput.getBoundingClientRect();
        const bodyRect = modalBody.getBoundingClientRect();
        const dateRect = dueDateInput.getBoundingClientRect();
        
        const titleVisible = titleRect.top >= bodyRect.top && titleRect.bottom <= bodyRect.bottom;
        const dateVisible = dateRect.top >= bodyRect.top && dateRect.bottom <= bodyRect.bottom;
        
        window.titleVisibleWithoutScroll = titleVisible;
        window.dateVisibleWithoutScroll = dateVisible;
        
        console.log(`[PRE] Title visible: ${titleVisible}, Date visible: ${dateVisible}`);
        console.log(`[PRE] User must scroll: ${!titleVisible || !dateVisible}`);
    }

    /**
     * Close the modal
     */
    closeModal() {
        this.modal.style.display = 'none';
        this.loadingIndicator.style.display = 'none';
        this.clearForm();
    }

    /**
     * Validate form
     */
    validateForm() {
        const title = document.getElementById('taskTitle').value.trim();
        const dueDate = document.getElementById('taskDueDate').value;
        const assignee = document.getElementById('memberSelect').value;
        
        let isValid = true;
        
        // Clear previous errors
        document.getElementById('titleError').textContent = '';
        document.getElementById('dueDateError').textContent = '';
        
        if (!title) {
            document.getElementById('titleError').textContent = 'Title is required';
            document.getElementById('titleError').classList.add('show');
            isValid = false;
        }
        
        if (!dueDate) {
            document.getElementById('dueDateError').textContent = 'Due date is required';
            document.getElementById('dueDateError').classList.add('show');
            isValid = false;
        }
        
        return isValid;
    }

    /**
     * Submit the task
     */
    async submitTask() {
        const submitStartTime = performance.now();
        
        if (!this.validateForm()) {
            console.log('[PRE] Form validation failed');
            return;
        }
        
        const task = {
            id: Date.now(),
            title: document.getElementById('taskTitle').value,
            description: document.getElementById('taskDescription').value,
            dueDate: document.getElementById('taskDueDate').value,
            assignee: document.getElementById('memberSelect').value,
            priority: document.getElementById('taskPriority').value,
            tags: Array.from(document.getElementById('tagSelect').selectedOptions).map(o => o.value),
            createdAt: new Date().toISOString()
        };
        
        this.tasks.push(task);
        
        const submitEndTime = performance.now();
        const submitTime = submitEndTime - submitStartTime;
        
        window.taskSubmitTime = submitTime;
        console.log(`[PRE] Task submitted in ${submitTime.toFixed(2)}ms`);
        
        this.showSuccess('Task created successfully!');
        this.closeModal();
        this.renderTasks();
    }

    /**
     * Show error message
     */
    showError(message) {
        this.statusMessage.textContent = message;
        this.statusMessage.className = 'status-message error';
        setTimeout(() => {
            this.statusMessage.textContent = '';
            this.statusMessage.className = 'status-message';
        }, 4000);
    }

    /**
     * Show success message
     */
    showSuccess(message) {
        this.statusMessage.textContent = message;
        this.statusMessage.className = 'status-message success';
        setTimeout(() => {
            this.statusMessage.textContent = '';
            this.statusMessage.className = 'status-message';
        }, 4000);
    }

    /**
     * Clear form
     */
    clearForm() {
        document.getElementById('taskTitle').value = '';
        document.getElementById('taskDueDate').value = '';
        document.getElementById('taskDescription').value = '';
        document.getElementById('memberSelect').value = '';
        document.getElementById('tagSelect').value = '';
        document.querySelectorAll('[name="attachments"]').forEach(cb => cb.checked = false);
    }

    /**
     * Render tasks in the list
     */
    renderTasks() {
        const taskListContainer = document.getElementById('taskListContainer');
        
        if (this.tasks.length === 0) {
            taskListContainer.innerHTML = '<p class="empty-state">No tasks yet. Create one to get started!</p>';
            return;
        }
        
        taskListContainer.innerHTML = this.tasks.map(task => `
            <div class="task-item">
                <div class="task-item-title">${this.escapeHtml(task.title)}</div>
                <div class="task-item-meta">
                    <span>Due: ${task.dueDate}</span>
                    <span>Priority: ${task.priority}</span>
                </div>
            </div>
        `).join('');
    }

    /**
     * Escape HTML to prevent XSS
     */
    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
}

// Initialize on document load
document.addEventListener('DOMContentLoaded', () => {
    window.taskModal = new TaskModalPre();
});
