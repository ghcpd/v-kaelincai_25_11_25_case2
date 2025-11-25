// Wizard State
let currentStep = 1;
const totalSteps = 3;
let lazyLoadedSteps = new Set();

// Form data storage
let formData = {
    title: '',
    description: '',
    dueDate: '',
    priority: 'medium',
    tags: [],
    assignee: null,
    attachments: []
};

// Performance tracking
window.performanceMetrics = {
    modalOpenStart: null,
    modalLoadComplete: null,
    firstFieldVisible: null,
    taskCreateStart: null,
    taskCreateComplete: null,
    step2LoadStart: null,
    step2LoadComplete: null,
    step3LoadStart: null,
    step3LoadComplete: null
};

// Simulate network latency from environment variable or default
const NETWORK_LATENCY = parseInt(localStorage.getItem('network_latency') || '50');
const TAGS_COUNT = parseInt(localStorage.getItem('tags_count') || '20');
const MEMBERS_COUNT = parseInt(localStorage.getItem('members_count') || '15');

// DOM Elements
const modal = document.getElementById('taskWizard');
const openModalBtn = document.getElementById('openModalBtn');
const closeBtn = document.querySelector('.close');
const cancelBtn = document.getElementById('cancelBtn');
const prevBtn = document.getElementById('prevBtn');
const nextBtn = document.getElementById('nextBtn');
const submitBtn = document.getElementById('submitBtn');
const taskForm = document.getElementById('taskForm');
const statusMessage = document.getElementById('statusMessage');

// Generate sample data (same as pre-improvement)
function generateTags(count) {
    const tagNames = ['urgent', 'bug', 'feature', 'enhancement', 'documentation', 'testing', 
                      'backend', 'frontend', 'database', 'security', 'performance', 'ui', 'ux',
                      'api', 'mobile', 'web', 'ios', 'android', 'design', 'review', 'refactor',
                      'deployment', 'infrastructure', 'monitoring', 'analytics', 'optimization'];
    const tags = [];
    for (let i = 0; i < count; i++) {
        tags.push({
            id: i + 1,
            name: tagNames[i % tagNames.length] + (i >= tagNames.length ? `-${Math.floor(i / tagNames.length)}` : '')
        });
    }
    return tags;
}

function generateMembers(count) {
    const firstNames = ['John', 'Jane', 'Alex', 'Sarah', 'Michael', 'Emily', 'David', 'Lisa', 
                        'Chris', 'Anna', 'Robert', 'Maria', 'James', 'Linda', 'Thomas'];
    const lastNames = ['Smith', 'Johnson', 'Williams', 'Brown', 'Jones', 'Garcia', 'Miller', 
                       'Davis', 'Rodriguez', 'Martinez', 'Hernandez', 'Lopez', 'Gonzalez'];
    const members = [];
    for (let i = 0; i < count; i++) {
        const firstName = firstNames[i % firstNames.length];
        const lastName = lastNames[i % lastNames.length];
        members.push({
            id: i + 1,
            name: `${firstName} ${lastName}${i >= firstNames.length ? ` ${Math.floor(i / firstNames.length)}` : ''}`,
            email: `${firstName.toLowerCase()}.${lastName.toLowerCase()}${i >= firstNames.length ? Math.floor(i / firstNames.length) : ''}@company.com`
        });
    }
    return members;
}

// Simulate API calls with network latency
async function fetchTags() {
    await new Promise(resolve => setTimeout(resolve, NETWORK_LATENCY + Math.random() * 100));
    return generateTags(TAGS_COUNT);
}

async function fetchMembers() {
    await new Promise(resolve => setTimeout(resolve, NETWORK_LATENCY + Math.random() * 100));
    return generateMembers(MEMBERS_COUNT);
}

async function fetchAttachments() {
    await new Promise(resolve => setTimeout(resolve, NETWORK_LATENCY + Math.random() * 50));
    return {
        maxSize: 10 * 1024 * 1024, // 10MB
        allowedTypes: ['.pdf', '.doc', '.docx', '.xls', '.xlsx', '.png', '.jpg', '.jpeg']
    };
}

// Lazy load Step 2 data (members and tags)
async function lazyLoadStep2() {
    if (lazyLoadedSteps.has(2)) return;
    
    window.performanceMetrics.step2LoadStart = Date.now();
    
    const membersContainer = document.getElementById('membersContainer');
    const tagsContainer = document.getElementById('tagsContainer');
    
    // Show loading state
    membersContainer.innerHTML = '<div class="loading"><span class="spinner"></span><span>Loading team members...</span></div>';
    tagsContainer.innerHTML = '<div class="loading"><span class="spinner"></span><span>Loading tags...</span></div>';
    
    // Load members and tags in parallel (improved!)
    const [members, tags] = await Promise.all([fetchMembers(), fetchTags()]);
    
    // Render members
    membersContainer.innerHTML = members.map(member => 
        `<span class="member-item" role="radio" tabindex="0" data-id="${member.id}" data-email="${member.email}">${member.name}</span>`
    ).join('');
    
    // Add click and keyboard handlers for members
    membersContainer.querySelectorAll('.member-item').forEach(item => {
        item.addEventListener('click', () => selectMember(item));
        item.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' || e.key === ' ') {
                e.preventDefault();
                selectMember(item);
            }
        });
    });
    
    // Render tags
    tagsContainer.innerHTML = tags.map(tag => 
        `<span class="tag-item" role="checkbox" tabindex="0" aria-checked="false" data-id="${tag.id}">${tag.name}</span>`
    ).join('');
    
    // Add click and keyboard handlers for tags
    tagsContainer.querySelectorAll('.tag-item').forEach(item => {
        item.addEventListener('click', () => toggleTag(item));
        item.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' || e.key === ' ') {
                e.preventDefault();
                toggleTag(item);
            }
        });
    });
    
    lazyLoadedSteps.add(2);
    window.performanceMetrics.step2LoadComplete = Date.now();
}

function selectMember(item) {
    document.querySelectorAll('.member-item').forEach(i => {
        i.classList.remove('selected');
        i.setAttribute('aria-checked', 'false');
    });
    item.classList.add('selected');
    item.setAttribute('aria-checked', 'true');
    formData.assignee = item.getAttribute('data-email');
}

function toggleTag(item) {
    item.classList.toggle('selected');
    const isSelected = item.classList.contains('selected');
    item.setAttribute('aria-checked', isSelected);
    const tagName = item.textContent;
    
    if (isSelected) {
        if (!formData.tags.includes(tagName)) {
            formData.tags.push(tagName);
        }
    } else {
        formData.tags = formData.tags.filter(t => t !== tagName);
    }
}

// Lazy load Step 3 data (attachments)
async function lazyLoadStep3() {
    if (lazyLoadedSteps.has(3)) return;
    
    window.performanceMetrics.step3LoadStart = Date.now();
    
    const attachmentsContainer = document.getElementById('attachmentsContainer');
    
    // Show loading state
    attachmentsContainer.innerHTML = '<div class="loading"><span class="spinner"></span><span>Loading attachments module...</span></div>';
    
    const attachmentConfig = await fetchAttachments();
    
    attachmentsContainer.innerHTML = `
        <div class="attachment-upload">
            <label for="fileInput" class="file-upload-btn" tabindex="0">
                📎 Choose Files
            </label>
            <input type="file" id="fileInput" multiple accept="${attachmentConfig.allowedTypes.join(',')}" aria-label="Attach files">
            <span class="file-hint">Max ${attachmentConfig.maxSize / (1024 * 1024)}MB per file</span>
        </div>
        <div id="fileList" class="file-list"></div>
    `;
    
    // File input handler
    const fileInput = document.getElementById('fileInput');
    const fileList = document.getElementById('fileList');
    const fileUploadBtn = document.querySelector('.file-upload-btn');
    
    fileUploadBtn.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' || e.key === ' ') {
            e.preventDefault();
            fileInput.click();
        }
    });
    
    fileInput.addEventListener('change', (e) => {
        formData.attachments = Array.from(e.target.files).map(f => f.name);
        fileList.innerHTML = Array.from(e.target.files)
            .map(file => `<div class="file-item">
                <span>${file.name}</span>
                <span class="file-hint">${(file.size / 1024).toFixed(1)}KB</span>
            </div>`)
            .join('');
    });
    
    // Update summary
    updateSummary();
    
    lazyLoadedSteps.add(3);
    window.performanceMetrics.step3LoadComplete = Date.now();
}

// Update task summary
function updateSummary() {
    const summaryDiv = document.getElementById('taskSummary');
    
    const summaryHTML = `
        <div class="summary-item">
            <span class="summary-label">Title:</span>
            <span class="summary-value">${formData.title || '(not set)'}</span>
        </div>
        <div class="summary-item">
            <span class="summary-label">Due Date:</span>
            <span class="summary-value">${formData.dueDate || '(not set)'}</span>
        </div>
        <div class="summary-item">
            <span class="summary-label">Priority:</span>
            <span class="summary-value">${formData.priority}</span>
        </div>
        <div class="summary-item">
            <span class="summary-label">Assignee:</span>
            <span class="summary-value">${formData.assignee || '(not assigned)'}</span>
        </div>
        <div class="summary-item">
            <span class="summary-label">Tags:</span>
            <span class="summary-value">${formData.tags.length > 0 ? formData.tags.join(', ') : '(none)'}</span>
        </div>
        <div class="summary-item">
            <span class="summary-label">Attachments:</span>
            <span class="summary-value">${formData.attachments.length} file(s)</span>
        </div>
    `;
    
    summaryDiv.innerHTML = summaryHTML;
}

// Navigate between wizard steps
function showStep(step) {
    // Hide all steps
    document.querySelectorAll('.wizard-step-content').forEach(content => {
        content.classList.remove('active');
    });
    
    // Update step indicators
    document.querySelectorAll('.step').forEach((stepEl, index) => {
        stepEl.classList.remove('active');
        if (index + 1 < step) {
            stepEl.classList.add('completed');
        } else {
            stepEl.classList.remove('completed');
        }
        stepEl.setAttribute('aria-selected', index + 1 === step);
    });
    
    // Show current step
    const currentStepContent = document.querySelector(`.wizard-step-content[data-step="${step}"]`);
    currentStepContent.classList.add('active');
    document.querySelector(`.step[data-step="${step}"]`).classList.add('active');
    
    // Update navigation buttons
    prevBtn.style.display = step > 1 ? 'inline-block' : 'none';
    nextBtn.style.display = step < totalSteps ? 'inline-block' : 'none';
    submitBtn.style.display = step === totalSteps ? 'inline-block' : 'none';
    
    // Lazy load data for the step
    if (step === 2) {
        lazyLoadStep2();
    } else if (step === 3) {
        lazyLoadStep3();
    }
    
    currentStep = step;
}

// Validate current step
function validateStep(step) {
    if (step === 1) {
        const title = document.getElementById('title').value.trim();
        const dueDate = document.getElementById('dueDate').value;
        
        let isValid = true;
        
        if (!title) {
            showFieldError('title', 'Task title is required');
            isValid = false;
        } else {
            hideFieldError('title');
        }
        
        if (!dueDate) {
            showFieldError('dueDate', 'Due date is required');
            isValid = false;
        } else {
            hideFieldError('dueDate');
        }
        
        if (isValid) {
            // Save step 1 data
            formData.title = title;
            formData.description = document.getElementById('description').value;
            formData.dueDate = dueDate;
            formData.priority = document.getElementById('priority').value;
        }
        
        return isValid;
    }
    
    return true;
}

function showFieldError(fieldId, message) {
    const field = document.getElementById(fieldId);
    const errorEl = document.getElementById(`${fieldId}-error`);
    field.parentElement.classList.add('error');
    errorEl.textContent = message;
    errorEl.classList.add('show');
}

function hideFieldError(fieldId) {
    const field = document.getElementById(fieldId);
    const errorEl = document.getElementById(`${fieldId}-error`);
    field.parentElement.classList.remove('error');
    errorEl.classList.remove('show');
}

// Open modal
openModalBtn.addEventListener('click', () => {
    window.performanceMetrics.modalOpenStart = Date.now();
    modal.classList.add('show');
    modal.setAttribute('data-modal-state', 'opening');
    
    // Modal opens instantly - first step is already loaded
    currentStep = 1;
    showStep(1);
    
    window.performanceMetrics.modalLoadComplete = Date.now();
    window.performanceMetrics.firstFieldVisible = Date.now();
    
    modal.setAttribute('data-modal-state', 'open');
    
    // Focus on first field
    setTimeout(() => {
        document.getElementById('title').focus();
    }, 100);
});

// Close modal
function closeModal() {
    modal.classList.remove('show');
    modal.setAttribute('data-modal-state', 'closed');
    taskForm.reset();
    
    // Reset wizard state
    currentStep = 1;
    lazyLoadedSteps.clear();
    formData = {
        title: '',
        description: '',
        dueDate: '',
        priority: 'medium',
        tags: [],
        assignee: null,
        attachments: []
    };
    
    showStep(1);
}

closeBtn.addEventListener('click', closeModal);
cancelBtn.addEventListener('click', closeModal);

// Close on outside click
modal.addEventListener('click', (e) => {
    if (e.target === modal) {
        closeModal();
    }
});

// Navigation buttons
nextBtn.addEventListener('click', () => {
    if (validateStep(currentStep)) {
        showStep(currentStep + 1);
    }
});

prevBtn.addEventListener('click', () => {
    showStep(currentStep - 1);
});

// Form submission
taskForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    
    window.performanceMetrics.taskCreateStart = Date.now();
    
    // Final validation
    if (!formData.title.trim()) {
        showStatus('Task title is required', 'error');
        return;
    }
    
    if (!formData.dueDate) {
        showStatus('Due date is required', 'error');
        return;
    }
    
    // Simulate API call
    await new Promise(resolve => setTimeout(resolve, 300));
    
    window.performanceMetrics.taskCreateComplete = Date.now();
    
    // Calculate metrics
    const metrics = {
        modalOpenTime: window.performanceMetrics.modalLoadComplete - window.performanceMetrics.modalOpenStart,
        timeToFirstField: window.performanceMetrics.firstFieldVisible - window.performanceMetrics.modalOpenStart,
        taskCreateTime: window.performanceMetrics.taskCreateComplete - window.performanceMetrics.taskCreateStart,
        totalTime: window.performanceMetrics.taskCreateComplete - window.performanceMetrics.modalOpenStart,
        lazyLoadingUsed: lazyLoadedSteps.size > 1,
        step2LoadTime: window.performanceMetrics.step2LoadComplete ? 
                       window.performanceMetrics.step2LoadComplete - window.performanceMetrics.step2LoadStart : null,
        step3LoadTime: window.performanceMetrics.step3LoadComplete ? 
                       window.performanceMetrics.step3LoadComplete - window.performanceMetrics.step3LoadStart : null
    };
    
    // Store metrics for test access
    localStorage.setItem('lastTaskMetrics', JSON.stringify(metrics));
    
    showStatus('Task created successfully!', 'success');
    closeModal();
    
    // Add to task list
    const taskList = document.querySelector('.task-list');
    const newTask = document.createElement('div');
    newTask.className = 'task-item';
    newTask.innerHTML = `
        <span class="task-title">${formData.title}</span>
        <span class="task-status">New</span>
    `;
    taskList.appendChild(newTask);
});

function showStatus(message, type = 'success') {
    statusMessage.textContent = message;
    statusMessage.className = `status-message show ${type}`;
    setTimeout(() => {
        statusMessage.classList.remove('show');
    }, 3000);
}

// Expose API for testing
window.testAPI = {
    openModal: () => openModalBtn.click(),
    closeModal: closeModal,
    getModalState: () => modal.getAttribute('data-modal-state'),
    getMetrics: () => window.performanceMetrics,
    getCurrentStep: () => currentStep,
    goToStep: (step) => {
        if (step >= 1 && step <= totalSteps) {
            showStep(step);
        }
    },
    setEnvironment: (config) => {
        if (config.network_latency) localStorage.setItem('network_latency', config.network_latency);
        if (config.tags_count) localStorage.setItem('tags_count', config.tags_count);
        if (config.members_count) localStorage.setItem('members_count', config.members_count);
    },
    fillForm: (data) => {
        if (data.title !== undefined) {
            document.getElementById('title').value = data.title;
            formData.title = data.title;
        }
        if (data.description !== undefined) {
            document.getElementById('description').value = data.description;
            formData.description = data.description;
        }
        if (data.dueDate !== undefined) {
            document.getElementById('dueDate').value = data.dueDate;
            formData.dueDate = data.dueDate;
        }
        if (data.priority !== undefined) {
            document.getElementById('priority').value = data.priority;
            formData.priority = data.priority;
        }
    },
    submitForm: () => {
        submitBtn.click();
    },
    getLastMetrics: () => {
        const metrics = localStorage.getItem('lastTaskMetrics');
        return metrics ? JSON.parse(metrics) : null;
    },
    getLazyLoadedSteps: () => Array.from(lazyLoadedSteps)
};

console.log('Post-improvement wizard loaded. Data loads lazily on demand.');
