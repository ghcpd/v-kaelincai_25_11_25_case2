/**
 * Post-Improvement Wizard Logic
 * Implements step-by-step wizard with lazy loading of heavy components
 */

class TaskWizardPost {
    constructor() {
        this.modal = document.getElementById('taskModal');
        this.createTaskBtn = document.getElementById('createTaskBtn');
        this.closeModalBtn = document.getElementById('closeModalBtn');
        this.cancelBtn = document.getElementById('cancelBtn');
        this.submitBtn = document.getElementById('submitBtn');
        this.nextBtn = document.getElementById('nextBtn');
        this.prevBtn = document.getElementById('prevBtn');
        this.loadingIndicator = document.getElementById('loadingIndicator');
        this.statusMessage = document.getElementById('statusMessage');
        
        this.currentStep = 1;
        this.totalSteps = 4;
        this.tasks = [];
        this.simulatedNetworkLatency = 50;
        this.lazyLoadedComponents = {
            members: false,
            tags: false,
            attachments: false
        };
        
        this.initEventListeners();
    }

    initEventListeners() {
        this.createTaskBtn.addEventListener('click', () => this.openModal());
        this.closeModalBtn.addEventListener('click', () => this.closeModal());
        this.cancelBtn.addEventListener('click', () => this.closeModal());
        this.nextBtn.addEventListener('click', () => this.goToNextStep());
        this.prevBtn.addEventListener('click', () => this.goToPrevStep());
        this.submitBtn.addEventListener('click', () => this.submitTask());
    }

    /**
     * IMPROVEMENT: Modal opens QUICKLY showing only Step 1
     */
    async openModal() {
        const openStartTime = performance.now();
        window.modalOpenStartTime = openStartTime;
        
        this.modal.style.display = 'flex';
        this.currentStep = 1;
        
        console.log('[POST] Opening modal with Step 1 only (fast)...');
        
        // Show wizard with only critical fields
        this.showStep(1);
        
        const openEndTime = performance.now();
        const openTime = openEndTime - openStartTime;
        
        window.modalOpenTime = openTime;
        console.log(`[POST] Modal opened in ${openTime.toFixed(2)}ms`);
        
        // Focus on first input for better UX
        const titleInput = document.getElementById('taskTitle');
        setTimeout(() => titleInput.focus(), 100);
        
        this.measureFirstFieldVisibility();
    }

    /**
     * IMPROVEMENT: Show only the current step
     */
    showStep(stepNumber) {
        // Hide all steps
        document.querySelectorAll('.wizard-step').forEach(step => {
            step.classList.remove('active');
        });
        
        // Show current step
        const currentStepEl = document.getElementById(`step${stepNumber}`);
        if (currentStepEl) {
            currentStepEl.classList.add('active');
        }
        
        // Update progress indicator
        document.querySelectorAll('.progress-step').forEach(step => {
            step.classList.remove('active');
        });
        const activeProgressStep = document.querySelector(`[data-step="${stepNumber}"]`);
        if (activeProgressStep) {
            activeProgressStep.classList.add('active');
        }
        
        // Update progress bar
        const progressPercentage = (stepNumber / this.totalSteps) * 100;
        document.getElementById('progressFill').style.width = `${progressPercentage}%`;
        
        // Update buttons
        this.updateNavigationButtons();
        
        // Lazy load heavy components when needed
        this.lazyLoadStepData(stepNumber);
    }

    /**
     * IMPROVEMENT: Lazy load components only when user reaches that step
     */
    async lazyLoadStepData(stepNumber) {
        if (stepNumber === 3 && !this.lazyLoadedComponents.members) {
            console.log('[POST] Lazy loading members on step 3 access...');
            await this.loadMembers();
            await this.loadTags();
        } else if (stepNumber === 4 && !this.lazyLoadedComponents.attachments) {
            console.log('[POST] Lazy loading attachments on step 4 access...');
            await this.loadAttachments();
        }
    }

    /**
     * IMPROVEMENT: Load members only when needed (step 3)
     */
    async loadMembers() {
        return new Promise((resolve) => {
            const memberSpinner = document.getElementById('memberSpinner');
            memberSpinner.style.display = 'inline-block';
            
            setTimeout(() => {
                const memberSelect = document.getElementById('memberSelect');
                memberSelect.innerHTML = '';
                
                // Generate 100 mock members only when requested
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
                
                members.forEach(member => {
                    const option = document.createElement('option');
                    option.value = member.id;
                    option.textContent = member.email;
                    memberSelect.appendChild(option);
                });
                
                memberSpinner.style.display = 'none';
                this.lazyLoadedComponents.members = true;
                
                console.log('[POST] Members loaded (100 items)');
                resolve();
            }, this.simulatedNetworkLatency);
        });
    }

    /**
     * IMPROVEMENT: Load tags only when needed (step 3)
     */
    async loadTags() {
        return new Promise((resolve) => {
            const tagSpinner = document.getElementById('tagSpinner');
            tagSpinner.style.display = 'inline-block';
            
            setTimeout(() => {
                const tagSelect = document.getElementById('tagSelect');
                tagSelect.innerHTML = '';
                
                // Generate 500 mock tags only when requested
                const tags = [];
                for (let i = 0; i < 500; i++) {
                    tags.push({
                        id: `tag_${i}`,
                        name: `Tag ${i + 1}`
                    });
                }
                
                tags.forEach(tag => {
                    const option = document.createElement('option');
                    option.value = tag.id;
                    option.textContent = tag.name;
                    tagSelect.appendChild(option);
                });
                
                tagSpinner.style.display = 'none';
                this.lazyLoadedComponents.tags = true;
                
                console.log('[POST] Tags loaded (500 items)');
                resolve();
            }, this.simulatedNetworkLatency);
        });
    }

    /**
     * IMPROVEMENT: Load attachments only when needed (step 4)
     */
    async loadAttachments() {
        return new Promise((resolve) => {
            // Note: In real app, show spinner in attachmentSelect
            const attachmentDiv = document.getElementById('attachmentSelect');
            const originalContent = attachmentDiv.innerHTML;
            attachmentDiv.innerHTML = '<p>Loading attachments...</p>';
            
            setTimeout(() => {
                attachmentDiv.innerHTML = '';
                
                // Generate 50 mock attachments only when requested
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
                
                this.lazyLoadedComponents.attachments = true;
                
                console.log('[POST] Attachments loaded (50 items)');
                resolve();
            }, this.simulatedNetworkLatency);
        });
    }

    /**
     * Update button visibility based on current step
     */
    updateNavigationButtons() {
        const isFirstStep = this.currentStep === 1;
        const isLastStep = this.currentStep === this.totalSteps;
        
        this.prevBtn.style.display = isFirstStep ? 'none' : 'inline-block';
        this.nextBtn.style.display = isLastStep ? 'none' : 'inline-block';
        this.submitBtn.style.display = isLastStep ? 'inline-block' : 'none';
    }

    /**
     * Advance to next step with validation
     */
    async goToNextStep() {
        // Validate current step
        if (!this.validateStep(this.currentStep)) {
            console.log(`[POST] Validation failed on step ${this.currentStep}`);
            return;
        }
        
        this.currentStep++;
        if (this.currentStep > this.totalSteps) {
            this.currentStep = this.totalSteps;
        }
        
        this.showStep(this.currentStep);
    }

    /**
     * Go back to previous step
     */
    goToPrevStep() {
        this.currentStep--;
        if (this.currentStep < 1) {
            this.currentStep = 1;
        }
        
        this.showStep(this.currentStep);
    }

    /**
     * Validate fields in current step
     */
    validateStep(step) {
        if (step === 1) {
            const title = document.getElementById('taskTitle').value.trim();
            const dueDate = document.getElementById('taskDueDate').value;
            
            let isValid = true;
            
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
        
        // Other steps don't have required fields
        return true;
    }

    /**
     * Measure time until important fields are visible
     */
    measureFirstFieldVisibility() {
        const titleInput = document.getElementById('taskTitle');
        const dueDateInput = document.getElementById('taskDueDate');
        const modalBody = document.querySelector('.wizard-body');
        
        const titleRect = titleInput.getBoundingClientRect();
        const bodyRect = modalBody.getBoundingClientRect();
        const dateRect = dueDateInput.getBoundingClientRect();
        
        const titleVisible = titleRect.top >= bodyRect.top && titleRect.bottom <= bodyRect.bottom;
        const dateVisible = dateRect.top >= bodyRect.top && dateRect.bottom <= bodyRect.bottom;
        
        window.titleVisibleWithoutScroll = titleVisible;
        window.dateVisibleWithoutScroll = dateVisible;
        
        console.log(`[POST] Title visible: ${titleVisible}, Date visible: ${dateVisible}`);
        console.log(`[POST] No scroll needed: ${titleVisible && dateVisible}`);
    }

    /**
     * Close the modal
     */
    closeModal() {
        this.modal.style.display = 'none';
        this.loadingIndicator.style.display = 'none';
        this.clearForm();
        this.currentStep = 1;
        this.lazyLoadedComponents = { members: false, tags: false, attachments: false };
    }

    /**
     * Submit the task
     */
    async submitTask() {
        const submitStartTime = performance.now();
        
        // Validate all steps
        if (!this.validateStep(1)) {
            console.log('[POST] Final validation failed');
            return;
        }
        
        const task = {
            id: Date.now(),
            title: document.getElementById('taskTitle').value,
            description: document.getElementById('taskDescription').value,
            dueDate: document.getElementById('taskDueDate').value,
            assignee: document.getElementById('memberSelect').value,
            priority: document.getElementById('taskPriority').value,
            estimate: document.getElementById('taskEstimate').value,
            tags: Array.from(document.getElementById('tagSelect').selectedOptions).map(o => o.value),
            createdAt: new Date().toISOString()
        };
        
        this.tasks.push(task);
        
        const submitEndTime = performance.now();
        const submitTime = submitEndTime - submitStartTime;
        
        window.taskSubmitTime = submitTime;
        console.log(`[POST] Task submitted in ${submitTime.toFixed(2)}ms`);
        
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
        document.getElementById('taskEstimate').value = '';
        document.getElementById('memberSelect').value = '';
        document.getElementById('tagSelect').value = '';
        
        // Clear error messages
        document.querySelectorAll('.error-message').forEach(el => {
            el.textContent = '';
            el.classList.remove('show');
        });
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
    window.taskWizard = new TaskWizardPost();
});
