// Global state
let modalOpenTime = null;
let allTagsLoaded = false;
let allMembersLoaded = false;
let allAttachmentsLoaded = false;

// Performance tracking
window.performanceMetrics = {
    modalOpenStart: null,
    modalLoadComplete: null,
    firstFieldVisible: null,
    taskCreateStart: null,
    taskCreateComplete: null
};

// Simulate network latency from environment variable or default
const NETWORK_LATENCY = parseInt(localStorage.getItem('network_latency') || '50');
const TAGS_COUNT = parseInt(localStorage.getItem('tags_count') || '20');
const MEMBERS_COUNT = parseInt(localStorage.getItem('members_count') || '15');

// DOM Elements
const modal = document.getElementById('taskModal');
const openModalBtn = document.getElementById('openModalBtn');
const closeBtn = document.querySelector('.close');
const cancelBtn = document.getElementById('cancelBtn');
const taskForm = document.getElementById('taskForm');
const statusMessage = document.getElementById('statusMessage');

// Generate sample data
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

// Load all data eagerly (pre-improvement behavior)
async function loadAllDataEagerly() {
    const tagsContainer = document.getElementById('tagsContainer');
    const membersContainer = document.getElementById('membersContainer');
    const attachmentsContainer = document.getElementById('attachmentsContainer');

    // Load tags
    const tags = await fetchTags();
    tagsContainer.classList.remove('loading');
    tagsContainer.classList.add('loaded');
    tagsContainer.innerHTML = tags.map(tag => 
        `<span class="tag-item" data-id="${tag.id}">${tag.name}</span>`
    ).join('');
    allTagsLoaded = true;

    // Add click handlers for tags
    tagsContainer.querySelectorAll('.tag-item').forEach(item => {
        item.addEventListener('click', () => {
            item.classList.toggle('selected');
        });
    });

    // Load members
    const members = await fetchMembers();
    membersContainer.classList.remove('loading');
    membersContainer.classList.add('loaded');
    membersContainer.innerHTML = members.map(member => 
        `<span class="member-item" data-id="${member.id}" data-email="${member.email}">${member.name}</span>`
    ).join('');
    allMembersLoaded = true;

    // Add click handlers for members
    membersContainer.querySelectorAll('.member-item').forEach(item => {
        item.addEventListener('click', () => {
            // Single select for members
            membersContainer.querySelectorAll('.member-item').forEach(i => i.classList.remove('selected'));
            item.classList.add('selected');
        });
    });

    // Load attachments
    const attachmentConfig = await fetchAttachments();
    attachmentsContainer.classList.remove('loading');
    attachmentsContainer.classList.add('loaded');
    attachmentsContainer.innerHTML = `
        <div class="attachment-upload">
            <input type="file" id="fileInput" multiple accept="${attachmentConfig.allowedTypes.join(',')}">
            <span class="file-hint">Max ${attachmentConfig.maxSize / (1024 * 1024)}MB</span>
        </div>
        <div id="fileList" class="file-list"></div>
    `;
    allAttachmentsLoaded = true;

    // File input handler
    const fileInput = document.getElementById('fileInput');
    const fileList = document.getElementById('fileList');
    fileInput.addEventListener('change', (e) => {
        fileList.innerHTML = Array.from(e.target.files)
            .map(file => `<div class="file-item">${file.name} (${(file.size / 1024).toFixed(1)}KB)</div>`)
            .join('');
    });

    // Mark all data loaded
    window.performanceMetrics.modalLoadComplete = Date.now();
    
    // Title field is now visible (but far down the page)
    window.performanceMetrics.firstFieldVisible = Date.now();
}

// Open modal
openModalBtn.addEventListener('click', async () => {
    window.performanceMetrics.modalOpenStart = Date.now();
    modal.classList.add('show');
    modalOpenTime = Date.now();
    
    // Mark modal as open for test automation
    modal.setAttribute('data-modal-state', 'opening');
    
    // Eagerly load ALL data before user can interact (BAD UX)
    await loadAllDataEagerly();
    
    modal.setAttribute('data-modal-state', 'open');
});

// Close modal
function closeModal() {
    modal.classList.remove('show');
    modal.setAttribute('data-modal-state', 'closed');
    taskForm.reset();
    
    // Reset loading states
    allTagsLoaded = false;
    allMembersLoaded = false;
    allAttachmentsLoaded = false;
    
    const tagsContainer = document.getElementById('tagsContainer');
    const membersContainer = document.getElementById('membersContainer');
    const attachmentsContainer = document.getElementById('attachmentsContainer');
    
    tagsContainer.className = 'tags-container loading';
    tagsContainer.innerHTML = '<span class="spinner"></span><span>Loading all tags...</span>';
    
    membersContainer.className = 'members-container loading';
    membersContainer.innerHTML = '<span class="spinner"></span><span>Loading all members...</span>';
    
    attachmentsContainer.className = 'attachments-container loading';
    attachmentsContainer.innerHTML = '<span class="spinner"></span><span>Loading attachments module...</span>';
}

closeBtn.addEventListener('click', closeModal);
cancelBtn.addEventListener('click', closeModal);

// Close on outside click
modal.addEventListener('click', (e) => {
    if (e.target === modal) {
        closeModal();
    }
});

// Form submission
taskForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    
    window.performanceMetrics.taskCreateStart = Date.now();
    
    // Get form data
    const formData = {
        title: document.getElementById('title').value,
        description: document.getElementById('description').value,
        dueDate: document.getElementById('dueDate').value,
        priority: document.getElementById('priority').value,
        tags: Array.from(document.querySelectorAll('.tag-item.selected')).map(el => el.textContent),
        assignee: document.querySelector('.member-item.selected')?.getAttribute('data-email') || null,
        attachments: document.getElementById('fileInput')?.files ? 
                     Array.from(document.getElementById('fileInput').files).map(f => f.name) : []
    };
    
    // Basic validation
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
    
    // Store metrics for test access
    localStorage.setItem('lastTaskMetrics', JSON.stringify({
        modalOpenTime: window.performanceMetrics.modalLoadComplete - window.performanceMetrics.modalOpenStart,
        timeToFirstField: window.performanceMetrics.firstFieldVisible - window.performanceMetrics.modalOpenStart,
        taskCreateTime: window.performanceMetrics.taskCreateComplete - window.performanceMetrics.taskCreateStart,
        totalTime: window.performanceMetrics.taskCreateComplete - window.performanceMetrics.modalOpenStart,
        allLoadedEagerly: allTagsLoaded && allMembersLoaded && allAttachmentsLoaded
    }));
    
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
    setEnvironment: (config) => {
        if (config.network_latency) localStorage.setItem('network_latency', config.network_latency);
        if (config.tags_count) localStorage.setItem('tags_count', config.tags_count);
        if (config.members_count) localStorage.setItem('members_count', config.members_count);
    },
    fillForm: (data) => {
        if (data.title !== undefined) document.getElementById('title').value = data.title;
        if (data.description !== undefined) document.getElementById('description').value = data.description;
        if (data.dueDate !== undefined) document.getElementById('dueDate').value = data.dueDate;
        if (data.priority !== undefined) document.getElementById('priority').value = data.priority;
    },
    submitForm: () => {
        const submitBtn = document.getElementById('submitBtn');
        submitBtn.click();
    },
    getLastMetrics: () => {
        const metrics = localStorage.getItem('lastTaskMetrics');
        return metrics ? JSON.parse(metrics) : null;
    }
};

console.log('Pre-improvement modal loaded. All data loads eagerly on modal open.');
