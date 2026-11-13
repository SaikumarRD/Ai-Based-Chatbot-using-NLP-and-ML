/**
 * AURA 3D — Minimalist & Futuristic Chatbot Frontend
 * Features:
 *  - Three.js Interactive 3D Holographic AI Core (reactive to typing/thinking)
 *  - REST API connection with graceful client-side fallback
 *  - Realistic Typewriter animation
 *  - Web Speech Recognition (Mic voice input) & Speech Synthesis (TTS voice output)
 *  - Multi-Domain Switcher (College, E-Commerce, General, or Custom JSON Upload)
 */

// ==========================================================================
// 1. THREE.JS 3D HOLOGRAPHIC SCENE
// ==========================================================================

const ThreeCore = {
  scene: null,
  camera: null,
  renderer: null,
  coreMesh: null,
  outerParticles: null,
  ring1: null,
  ring2: null,
  
  targetSpeed: 0.006,
  currentSpeed: 0.006,
  pulseScale: 1.0,
  targetScale: 1.0,
  mouseX: 0,
  mouseY: 0,
  state: 'idle', // 'idle' | 'typing' | 'thinking'

  init() {
    const container = document.getElementById('canvas-container');
    if (!container || typeof THREE === 'undefined') return;

    this.scene = new THREE.Scene();

    this.camera = new THREE.PerspectiveCamera(
      45,
      window.innerWidth / window.innerHeight,
      0.1,
      1000
    );
    this.camera.position.z = 8;
    this.camera.position.y = 1.2;

    this.renderer = new THREE.WebGLRenderer({ alpha: true, antialias: true });
    this.renderer.setSize(window.innerWidth, window.innerHeight);
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    container.appendChild(this.renderer.domElement);

    // Inner Wireframe Core
    const coreGeo = new THREE.IcosahedronGeometry(1.6, 2);
    const coreMat = new THREE.MeshBasicMaterial({
      color: 0x00f2fe,
      wireframe: true,
      transparent: true,
      opacity: 0.35,
    });
    this.coreMesh = new THREE.Mesh(coreGeo, coreMat);
    this.scene.add(this.coreMesh);

    // Outer Particle Cloud
    const particleCount = 400;
    const particleGeo = new THREE.BufferGeometry();
    const positions = new Float32Array(particleCount * 3);

    for (let i = 0; i < particleCount * 3; i += 3) {
      const u = Math.random();
      const v = Math.random();
      const theta = u * 2.0 * Math.PI;
      const phi = Math.acos(2.0 * v - 1.0);
      const r = 2.4 + Math.random() * 0.8;

      positions[i] = r * Math.sin(phi) * Math.cos(theta);
      positions[i + 1] = r * Math.sin(phi) * Math.sin(theta);
      positions[i + 2] = r * Math.cos(phi);
    }
    particleGeo.setAttribute('position', new THREE.BufferAttribute(positions, 3));

    const particleMat = new THREE.PointsMaterial({
      color: 0x4facfe,
      size: 0.04,
      transparent: true,
      opacity: 0.65,
    });
    this.outerParticles = new THREE.Points(particleGeo, particleMat);
    this.scene.add(this.outerParticles);

    // Orbital Rings
    const ringGeo1 = new THREE.TorusGeometry(3.0, 0.015, 8, 80);
    const ringMat1 = new THREE.MeshBasicMaterial({
      color: 0x00f2fe,
      transparent: true,
      opacity: 0.25,
    });
    this.ring1 = new THREE.Mesh(ringGeo1, ringMat1);
    this.ring1.rotation.x = Math.PI / 3;
    this.scene.add(this.ring1);

    const ringGeo2 = new THREE.TorusGeometry(3.4, 0.012, 8, 80);
    const ringMat2 = new THREE.MeshBasicMaterial({
      color: 0x7f00ff,
      transparent: true,
      opacity: 0.2,
    });
    this.ring2 = new THREE.Mesh(ringGeo2, ringMat2);
    this.ring2.rotation.y = Math.PI / 4;
    this.scene.add(this.ring2);

    // Subtle Ambient Light
    const ambientLight = new THREE.AmbientLight(0xffffff, 0.8);
    this.scene.add(ambientLight);

    // Mouse Parallax
    window.addEventListener('mousemove', (e) => {
      this.mouseX = (e.clientX / window.innerWidth - 0.5) * 0.5;
      this.mouseY = (e.clientY / window.innerHeight - 0.5) * 0.5;
    });

    window.addEventListener('resize', () => this.onResize());
    this.animate();
  },

  setState(newState) {
    this.state = newState;
    if (newState === 'thinking') {
      this.targetSpeed = 0.045;
      this.targetScale = 1.15;
    } else if (newState === 'typing') {
      this.targetSpeed = 0.018;
      this.targetScale = 1.05;
    } else {
      this.targetSpeed = 0.006;
      this.targetScale = 1.0;
    }
  },

  animate() {
    requestAnimationFrame(() => this.animate());

    // Smooth speed & scale transition
    this.currentSpeed += (this.targetSpeed - this.currentSpeed) * 0.05;
    this.pulseScale += (this.targetScale - this.pulseScale) * 0.05;

    // Rotate core & rings
    if (this.coreMesh) {
      this.coreMesh.rotation.y += this.currentSpeed;
      this.coreMesh.rotation.x += this.currentSpeed * 0.5;
      this.coreMesh.scale.set(this.pulseScale, this.pulseScale, this.pulseScale);
    }

    if (this.outerParticles) {
      this.outerParticles.rotation.y -= this.currentSpeed * 0.4;
      this.outerParticles.rotation.z += this.currentSpeed * 0.2;
    }

    if (this.ring1) {
      this.ring1.rotation.z += this.currentSpeed * 0.8;
    }

    if (this.ring2) {
      this.ring2.rotation.x += this.currentSpeed * 0.6;
    }

    // Parallax Tilt
    this.scene.rotation.y += (this.mouseX - this.scene.rotation.y) * 0.05;
    this.scene.rotation.x += (this.mouseY - this.scene.rotation.x) * 0.05;

    this.renderer.render(this.scene, this.camera);
  },

  onResize() {
    if (!this.camera || !this.renderer) return;
    this.camera.aspect = window.innerWidth / window.innerHeight;
    this.camera.updateProjectionMatrix();
    this.renderer.setSize(window.innerWidth, window.innerHeight);
  }
};

// ==========================================================================
// 2. DOMAIN PRESETS & SUGGESTIONS
// ==========================================================================

const DOMAIN_DATA = {
  college: {
    name: "College Admission",
    bot_name: "Admission AI",
    welcome: "🎓 Hello! Welcome to the Admission Portal Assistant. Ask me about courses, fees, eligibility, hostel, or campus life!",
    suggestions: ["Courses offered", "Fee structure", "Eligibility criteria", "Hostel facility", "Admission deadline", "Campus location"]
  },
  ecommerce: {
    name: "E-Commerce Assistant",
    bot_name: "Nova Commerce AI",
    welcome: "🛍️ Welcome to Nova Store! Need help tracking an order, checking shipping times, or processing a return?",
    suggestions: ["Track my order", "Shipping cost", "Return policy", "Payment options", "Discount code", "Contact support"]
  },
  general: {
    name: "General Assistant",
    bot_name: "Nexus AI",
    welcome: "⚡ Hello! I am Nexus, your intent-powered AI companion. How can I assist your workflow today?",
    suggestions: ["What can you do?", "How does this chatbot work?", "Give me a productivity tip", "Explain NLP and ML", "Inspire me"]
  }
};

// ==========================================================================
// 3. MAIN APPLICATION CONTROLLER
// ==========================================================================

class ChatApp {
  constructor() {
    this.messagesContainer = document.getElementById('messages-container');
    this.suggestionsBar = document.getElementById('suggestions-bar');
    this.userInput = document.getElementById('user-input');
    this.sendBtn = document.getElementById('send-btn');
    this.micBtn = document.getElementById('mic-btn');
    this.ttsToggle = document.getElementById('tts-toggle');
    this.clearBtn = document.getElementById('clear-chat');
    this.domainSelect = document.getElementById('domain-select');
    this.fileInput = document.getElementById('json-file-input');
    this.botNameEl = document.getElementById('bot-name');
    this.domainBadgeEl = document.getElementById('domain-badge');

    this.currentDomain = 'general';
    this.isTTSActive = false;
    this.isRecording = false;
    this.isGenerating = false;
    this.recognition = null;

    this.init();
  }

  init() {
    ThreeCore.init();
    this.setupSpeechRecognition();
    this.bindEvents();
    this.switchDomain(this.currentDomain);
  }

  bindEvents() {
    // Send message on click
    this.sendBtn.addEventListener('click', () => this.handleSend());

    // Enter to send, Shift+Enter for newline
    this.userInput.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        this.handleSend();
      }
    });

    // 3D Visual feedback on user typing
    let typingTimer;
    this.userInput.addEventListener('input', () => {
      this.autoResizeInput();
      ThreeCore.setState('typing');
      clearTimeout(typingTimer);
      typingTimer = setTimeout(() => {
        if (!this.isGenerating) ThreeCore.setState('idle');
      }, 800);
    });

    // Mic button
    this.micBtn.addEventListener('click', () => this.toggleSpeechRecognition());

    // TTS toggle
    this.ttsToggle.addEventListener('click', () => {
      this.isTTSActive = !this.isTTSActive;
      this.ttsToggle.classList.toggle('active', this.isTTSActive);
      if (this.isTTSActive) {
        this.speak("Voice output enabled.");
      }
    });

    // Clear chat
    this.clearBtn.addEventListener('click', () => {
      this.messagesContainer.innerHTML = '';
      this.addAssistantMessage(DOMAIN_DATA[this.currentDomain]?.welcome || "Chat cleared! How can I help you?", {
        tag: "greeting",
        confidence: 1.0,
        method: "system"
      });
    });

    // Domain switcher
    this.domainSelect.addEventListener('change', (e) => {
      const val = e.target.value;
      if (val === 'upload') {
        this.fileInput.click();
      } else {
        this.switchDomain(val);
      }
    });

    // File input for custom JSON
    this.fileInput.addEventListener('change', (e) => {
      const file = e.target.files[0];
      if (file) {
        this.uploadCustomDomain(file);
      }
      this.fileInput.value = '';
    });
  }

  autoResizeInput() {
    this.userInput.style.height = 'auto';
    this.userInput.style.height = Math.min(this.userInput.scrollHeight, 120) + 'px';
  }

  setupSpeechRecognition() {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (SpeechRecognition) {
      this.recognition = new SpeechRecognition();
      this.recognition.continuous = false;
      this.recognition.interimResults = false;
      this.recognition.lang = 'en-US';

      this.recognition.onstart = () => {
        this.isRecording = true;
        this.micBtn.classList.add('recording');
        ThreeCore.setState('typing');
      };

      this.recognition.onresult = (event) => {
        const transcript = event.results[0][0].transcript;
        this.userInput.value = transcript;
        this.autoResizeInput();
        this.handleSend();
      };

      this.recognition.onerror = () => {
        this.stopRecording();
      };

      this.recognition.onend = () => {
        this.stopRecording();
      };
    } else {
      this.micBtn.style.display = 'none';
    }
  }

  toggleSpeechRecognition() {
    if (!this.recognition) return;
    if (this.isRecording) {
      this.recognition.stop();
    } else {
      this.recognition.start();
    }
  }

  stopRecording() {
    this.isRecording = false;
    this.micBtn.classList.remove('recording');
    ThreeCore.setState('idle');
  }

  speak(text) {
    if (!this.isTTSActive || !window.speechSynthesis) return;
    window.speechSynthesis.cancel();
    const cleanText = text.replace(/🤖|🎓|🛍️|⚡/g, '').trim();
    const utterance = new SpeechSynthesisUtterance(cleanText);
    utterance.rate = 1.05;
    window.speechSynthesis.speak(utterance);
  }

  switchDomain(domainKey) {
    this.currentDomain = domainKey;
    const info = DOMAIN_DATA[domainKey] || DOMAIN_DATA.general;

    this.botNameEl.textContent = info.bot_name;
    this.domainBadgeEl.textContent = info.name;

    // Notify backend
    fetch('/api/switch-domain', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ domain_id: domainKey })
    }).catch(() => {
      // Graceful offline fallback
    });

    // Reset messages and load welcome
    this.messagesContainer.innerHTML = '';
    this.addAssistantMessage(info.welcome, {
      tag: "welcome",
      confidence: 1.0,
      method: "preset"
    });

    // Render suggestions
    this.renderSuggestions(info.suggestions);
  }

  renderSuggestions(suggestions = []) {
    this.suggestionsBar.innerHTML = '';
    suggestions.forEach(query => {
      const chip = document.createElement('button');
      chip.className = 'chip-btn';
      chip.textContent = query;
      chip.addEventListener('click', () => {
        this.userInput.value = query;
        this.handleSend();
      });
      this.suggestionsBar.appendChild(chip);
    });
  }

  async uploadCustomDomain(file) {
    try {
      const text = await file.text();
      const json = JSON.parse(text);

      if (!json.intents || !Array.isArray(json.intents)) {
        alert("Invalid format: JSON must contain an 'intents' array.");
        return;
      }

      const domainName = json.domain || file.name.replace('.json', '');
      const botName = json.bot_name || 'Custom AI';
      const welcome = json.welcome_message || `Dataset loaded (${json.intents.length} intents). Ready for queries!`;

      // Post to backend
      const res = await fetch('/api/upload-domain', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(json)
      });

      this.botNameEl.textContent = botName;
      this.domainBadgeEl.textContent = domainName;

      // Extract suggestions from patterns
      const customSuggestions = [];
      json.intents.slice(0, 5).forEach(it => {
        if (it.patterns && it.patterns[0]) customSuggestions.push(it.patterns[0]);
      });

      this.messagesContainer.innerHTML = '';
      this.addAssistantMessage(welcome, {
        tag: "custom",
        confidence: 1.0,
        method: "upload"
      });
      this.renderSuggestions(customSuggestions);

    } catch (err) {
      alert("Error reading JSON file: " + err.message);
    }
  }

  async handleSend() {
    const text = this.userInput.value.trim();
    if (!text || this.isGenerating) return;

    this.userInput.value = '';
    this.userInput.style.height = 'auto';

    // Append User message
    this.addUserMessage(text);

    // Update 3D state to thinking
    this.isGenerating = true;
    this.sendBtn.disabled = true;
    ThreeCore.setState('thinking');

    try {
      // Request prediction from Flask REST backend
      const res = await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: text })
      });

      if (!res.ok) throw new Error('API request failed');
      const data = await res.json();
      
      this.typeAssistantMessage(data.response, data);

    } catch (err) {
      // Graceful client-side fallback if backend isn't running
      const fallbackReply = this.clientSideFallback(text);
      this.typeAssistantMessage(fallbackReply.response, fallbackReply);
    }
  }

  clientSideFallback(query) {
    const q = query.toLowerCase();
    if (q.includes('fee') || q.includes('cost')) {
      return { response: "Fee details vary by semester and course. Please refer to the official brochure or fee desk.", tag: "fees", confidence: 0.95, method: "keyword" };
    }
    if (q.includes('course') || q.includes('program')) {
      return { response: "Multiple degree programs and specialization tracks are available.", tag: "courses", confidence: 0.95, method: "keyword" };
    }
    if (q.includes('hi') || q.includes('hello')) {
      return { response: "Hello there! How can I assist you today?", tag: "greeting", confidence: 0.99, method: "keyword" };
    }
    return {
      response: "🤖 Server offline or response received: Try starting the Python backend (`python backend/server.py`) for full ML intent classification!",
      tag: "fallback",
      confidence: 0.5,
      method: "client-fallback"
    };
  }

  addUserMessage(text) {
    const row = document.createElement('div');
    row.className = 'message-row user';
    row.innerHTML = `
      <div class="message-avatar">U</div>
      <div class="message-content">
        <div class="message-bubble">${this.escapeHTML(text)}</div>
      </div>
    `;
    this.messagesContainer.appendChild(row);
    this.scrollToBottom();
  }

  addAssistantMessage(text, meta) {
    const row = document.createElement('div');
    row.className = 'message-row assistant';
    
    const metaHTML = meta ? `
      <div class="message-meta">
        <span class="meta-badge">${meta.tag || 'intent'}</span>
        <span>${Math.round((meta.confidence || 0) * 100)}% match &bull; ${meta.method || 'nlp'}</span>
      </div>
    ` : '';

    row.innerHTML = `
      <div class="message-avatar">AI</div>
      <div class="message-content">
        <div class="message-bubble">${this.escapeHTML(text)}</div>
        ${metaHTML}
      </div>
    `;
    this.messagesContainer.appendChild(row);
    this.scrollToBottom();
  }

  typeAssistantMessage(fullText, meta) {
    const row = document.createElement('div');
    row.className = 'message-row assistant';

    const bubble = document.createElement('div');
    bubble.className = 'message-bubble';

    const cursor = document.createElement('span');
    cursor.className = 'typing-cursor';

    const contentDiv = document.createElement('div');
    contentDiv.className = 'message-content';
    contentDiv.appendChild(bubble);

    row.innerHTML = `<div class="message-avatar">AI</div>`;
    row.appendChild(contentDiv);
    this.messagesContainer.appendChild(row);

    let charIndex = 0;
    const speed = 12; // ms per character

    const typeInterval = setInterval(() => {
      if (charIndex < fullText.length) {
        bubble.textContent = fullText.slice(0, charIndex + 1);
        bubble.appendChild(cursor);
        charIndex++;
        this.scrollToBottom();
      } else {
        clearInterval(typeInterval);
        cursor.remove();
        
        // Append metadata tag
        if (meta) {
          const metaDiv = document.createElement('div');
          metaDiv.className = 'message-meta';
          metaDiv.innerHTML = `
            <span class="meta-badge">${meta.tag || 'intent'}</span>
            <span>${Math.round((meta.confidence || 0) * 100)}% match &bull; ${meta.method || 'nlp'}</span>
          `;
          contentDiv.appendChild(metaDiv);
        }

        // Voice TTS trigger
        this.speak(fullText);

        // Reset state
        this.isGenerating = false;
        this.sendBtn.disabled = false;
        ThreeCore.setState('idle');
      }
    }, speed);
  }

  scrollToBottom() {
    this.messagesContainer.scrollTop = this.messagesContainer.scrollHeight;
  }

  escapeHTML(str) {
    return str.replace(/[&<>'"]/g, 
      tag => ({
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        "'": '&#39;',
        '"': '&quot;'
      }[tag] || tag)
    );
  }
}

// Instantiate on DOM ready
document.addEventListener('DOMContentLoaded', () => {
  window.app = new ChatApp();
});

