(function () {
    'use strict';

    // =========================================================================
    // LIGHTWEIGHT SECTION REVEAL (Zero External CDN / Zero Layout Lock)
    // =========================================================================
    const revealEls = document.querySelectorAll('[data-reveal]');
    if ('IntersectionObserver' in window && revealEls.length > 0) {
        const revealObserver = new IntersectionObserver(
            (entries, observer) => {
                entries.forEach((entry) => {
                    if (entry.isIntersecting) {
                        entry.target.classList.add('reveal-visible');
                        observer.unobserve(entry.target);
                    }
                });
            },
            { rootMargin: '0px 0px -40px 0px', threshold: 0.05 }
        );
        revealEls.forEach((el) => revealObserver.observe(el));
    } else {
        revealEls.forEach((el) => el.classList.add('reveal-visible'));
    }

    // =========================================================================
    // ROBUST MOBILE MENU ENGINE (Event Delegation)
    // =========================================================================
    function openMobileMenu() {
        const mobileMenu = document.getElementById('mobile-menu');
        const iconOpen = document.getElementById('icon-open');
        const iconClose = document.getElementById('icon-close');
        const toggleBtn = document.getElementById('menu-toggle');
        if (!mobileMenu) return;
        mobileMenu.classList.remove('menu-closed');
        mobileMenu.classList.add('menu-open');
        toggleBtn?.setAttribute('aria-expanded', 'true');
        iconOpen?.classList.add('hidden');
        iconClose?.classList.remove('hidden');
    }

    function closeMobileMenu() {
        const mobileMenu = document.getElementById('mobile-menu');
        const iconOpen = document.getElementById('icon-open');
        const iconClose = document.getElementById('icon-close');
        const toggleBtn = document.getElementById('menu-toggle');
        if (!mobileMenu) return;
        mobileMenu.classList.add('menu-closed');
        mobileMenu.classList.remove('menu-open');
        toggleBtn?.setAttribute('aria-expanded', 'false');
        iconOpen?.classList.remove('hidden');
        iconClose?.classList.add('hidden');
    }

    document.addEventListener('click', function (e) {
        const toggleBtn = e.target.closest('#menu-toggle');
        const mobileMenu = document.getElementById('mobile-menu');

        if (toggleBtn) {
            e.stopPropagation();
            if (mobileMenu?.classList.contains('menu-open')) {
                closeMobileMenu();
            } else {
                openMobileMenu();
            }
            return;
        }

        if (mobileMenu && mobileMenu.classList.contains('menu-open') && !mobileMenu.contains(e.target)) {
            closeMobileMenu();
        }
    });

    document.addEventListener('keydown', function (e) {
        if (e.key === 'Escape') {
            closeMobileMenu();
        }
    });

    // =========================================================================
    // SCROLLSPY & SMOOTH SCROLL ENGINE
    // =========================================================================
    const sections = document.querySelectorAll('section[id]');
    const desktopNavLinks = document.querySelectorAll('.nav-link[data-section]');
    const mobileNavLinks = document.querySelectorAll('.mobile-nav-link[data-section]');

    function setActiveNav(sectionId) {
        desktopNavLinks.forEach((link) => {
            link.classList.toggle('nav-active', link.getAttribute('data-section') === sectionId);
        });
        mobileNavLinks.forEach((link) => {
            link.classList.toggle('nav-active', link.getAttribute('data-section') === sectionId);
        });
    }

    if ('IntersectionObserver' in window && sections.length > 0) {
        const sectionObserver = new IntersectionObserver(
            (entries) => {
                entries.forEach((entry) => {
                    if (entry.isIntersecting) {
                        setActiveNav(entry.target.id);
                    }
                });
            },
            { root: null, rootMargin: '-20% 0px -60% 0px', threshold: 0 }
        );
        sections.forEach((sec) => sectionObserver.observe(sec));
    }

    function smoothScrollTo(targetId) {
        const targetEl = document.getElementById(targetId);
        if (!targetEl) return;

        const headerOffset = 80;
        const rect = targetEl.getBoundingClientRect();
        const scrollTop = window.pageYOffset || document.documentElement.scrollTop;
        const offsetPosition = rect.top + scrollTop - headerOffset;

        window.scrollTo({
            top: targetId === 'home' ? 0 : Math.max(0, offsetPosition),
            behavior: 'smooth',
        });

        setActiveNav(targetId);
    }

    document.addEventListener('click', function (e) {
        const link = e.target.closest('a[href*="#"]');
        if (!link) return;

        const href = link.getAttribute('href');
        if (!href) return;

        const hashIndex = href.indexOf('#');
        if (hashIndex === -1) return;

        const targetId = href.substring(hashIndex + 1);
        if (!targetId) return;

        const targetEl = document.getElementById(targetId);
        if (targetEl) {
            e.preventDefault();
            closeMobileMenu();
            smoothScrollTo(targetId);

            if (window.history && window.history.pushState) {
                window.history.pushState(null, '', '#' + targetId);
            } else {
                window.location.hash = targetId;
            }
        }
    });

    window.addEventListener('DOMContentLoaded', function () {
        const path = window.location.pathname.replace(/^\/|\/$/g, '');
        const hash = window.location.hash.replace('#', '');
        const targetId = hash || (path === 'contact' ? 'contact' : path !== '' ? path : '');

        if (targetId && targetId !== 'home' && document.getElementById(targetId)) {
            setTimeout(function () {
                smoothScrollTo(targetId);
            }, 80);
        }
    });

    // =========================================================================
    // PROJECT DOMAIN FILTER + INSTANT SEARCH + PROGRESSIVE EXPAND
    // =========================================================================
    let activeProjectFilter = 'all';
    let showAllProjects = false;

    function applyProjectFilters() {
        const searchInput = document.getElementById('project-search');
        const query = (searchInput ? searchInput.value : '').toLowerCase().trim();
        const cards = document.querySelectorAll('.project-card');
        const isFiltered = activeProjectFilter !== 'all' || query.length > 0;
        let visibleCount = 0;

        cards.forEach((card, index) => {
            const cardCategory = (card.getAttribute('data-category') || '').toLowerCase();
            const cardSearch = (card.getAttribute('data-search') || '').toLowerCase();
            const matchesCategory = activeProjectFilter === 'all' || cardCategory === activeProjectFilter;
            const matchesQuery = query.length === 0 || cardSearch.includes(query);
            const matchesVisibilityBudget = isFiltered || showAllProjects || index < 6;

            if (matchesCategory && matchesQuery && matchesVisibilityBudget) {
                card.classList.remove('hidden');
                visibleCount += 1;
            } else {
                card.classList.add('hidden');
            }
        });

        const emptyState = document.getElementById('projects-empty-state');
        if (emptyState) {
            emptyState.classList.toggle('hidden', visibleCount > 0 || cards.length === 0);
        }

        const expandWrap = document.getElementById('projects-expand-wrap');
        if (expandWrap) {
            expandWrap.classList.toggle('hidden', isFiltered || showAllProjects);
        }
    }

    document.addEventListener('click', function (e) {
        const filterBtn = e.target.closest('.filter-btn[data-filter]');
        if (filterBtn) {
            activeProjectFilter = (filterBtn.getAttribute('data-filter') || 'all').toLowerCase().trim();
            document.querySelectorAll('.filter-btn').forEach((btn) => {
                const isSelected = btn === filterBtn;
                btn.classList.toggle('active', isSelected);
                btn.classList.toggle('border-sky-500/60', isSelected);
                btn.classList.toggle('text-sky-300', isSelected);
                btn.classList.toggle('bg-sky-500/10', isSelected);
                btn.classList.toggle('border-slate-800', !isSelected);
                btn.classList.toggle('text-slate-300', !isSelected);
                btn.setAttribute('aria-selected', isSelected ? 'true' : 'false');
            });
            applyProjectFilters();
            return;
        }

        if (e.target.closest('#projects-expand-btn')) {
            showAllProjects = true;
            applyProjectFilters();
            return;
        }

        if (e.target.closest('#projects-reset-filter-btn')) {
            activeProjectFilter = 'all';
            const searchInput = document.getElementById('project-search');
            if (searchInput) searchInput.value = '';
            const allBtn = document.querySelector('.filter-btn[data-filter="all"]');
            if (allBtn) {
                document.querySelectorAll('.filter-btn').forEach((btn) => {
                    const isAll = btn === allBtn;
                    btn.classList.toggle('active', isAll);
                    btn.setAttribute('aria-selected', isAll ? 'true' : 'false');
                });
            }
            applyProjectFilters();
        }
    });

    const projectSearchEl = document.getElementById('project-search');
    if (projectSearchEl) {
        projectSearchEl.addEventListener('input', applyProjectFilters);
    }

    // =========================================================================
    // IMAGE ERROR FALLBACK (Graceful Degradation)
    // =========================================================================
    document.addEventListener(
        'error',
        function (e) {
            const img = e.target;
            if (img && img.tagName === 'IMG' && img.dataset.fallbackSrc && !img.dataset.fallbackApplied) {
                img.dataset.fallbackApplied = '1';
                img.src = img.dataset.fallbackSrc;
            }
        },
        true
    );

    // =========================================================================
    // LAZY CSRF + ASYNC CONTACT FORM CONTROLLER
    // =========================================================================
    (function initContactForm() {
        const form = document.getElementById('contact-form');
        if (!form) return;

        const csrfEndpoint = form.dataset.csrfUrl || '/api/v1/csrf/';
        const csrfInput = document.getElementById('csrf-token-input');
        let csrfPromise = null;

        async function ensureCsrfToken() {
            if (csrfInput && csrfInput.value) {
                return csrfInput.value;
            }
            if (!csrfPromise) {
                csrfPromise = fetch(csrfEndpoint, {
                    method: 'GET',
                    credentials: 'same-origin',
                    headers: { Accept: 'application/json' },
                })
                    .then((res) => (res.ok ? res.json() : null))
                    .then((data) => {
                        const token = data && data.csrfToken ? data.csrfToken : '';
                        if (csrfInput && token) {
                            csrfInput.value = token;
                        }
                        return token;
                    })
                    .catch(() => '')
                    .finally(() => {
                        csrfPromise = null;
                    });
            }
            return csrfPromise;
        }

        // Prefetch CSRF token lazily when visitor starts interacting with form
        form.addEventListener('focusin', function () {
            ensureCsrfToken();
        }, { once: true });

        const submitBtn = document.getElementById('contact-submit-btn');
        const submitText = document.getElementById('submit-text');
        const submitIcon = document.getElementById('submit-icon');
        const submitSpinner = document.getElementById('submit-spinner');
        const alertBox = document.getElementById('contact-alert');
        const successState = document.getElementById('contact-success-state');
        const successMsg = document.getElementById('contact-success-msg');
        const resetBtn = document.getElementById('contact-reset-btn');

        function clearErrors() {
            ['name', 'email', 'subject', 'message'].forEach((field) => {
                const el = document.getElementById(`err-${field}`);
                if (el) {
                    el.textContent = '';
                    el.classList.add('hidden');
                }
            });
            if (alertBox) {
                alertBox.className = 'hidden mb-5 rounded-xl p-4 text-xs md:text-sm transition-all';
                alertBox.textContent = '';
            }
        }

        function showAlert(message, type) {
            if (!alertBox) return;
            alertBox.classList.remove('hidden');
            if (type === 'success') {
                alertBox.className =
                    'mb-5 rounded-xl p-4 text-xs md:text-sm bg-emerald-950/60 border border-emerald-500/40 text-emerald-200 transition-all';
            } else {
                alertBox.className =
                    'mb-5 rounded-xl p-4 text-xs md:text-sm bg-rose-950/60 border border-rose-500/40 text-rose-200 transition-all';
            }
            alertBox.textContent = message;
        }

        function setLoading(isLoading) {
            if (!submitBtn) return;
            submitBtn.disabled = isLoading;
            if (isLoading) {
                submitSpinner?.classList.remove('hidden');
                submitSpinner?.classList.add('inline-flex');
                submitIcon?.classList.add('hidden');
                if (submitText) submitText.textContent = 'Mengirim Pesan...';
            } else {
                submitSpinner?.classList.add('hidden');
                submitSpinner?.classList.remove('inline-flex');
                submitIcon?.classList.remove('hidden');
                if (submitText) submitText.textContent = 'Kirim Pesan';
            }
        }

        form.addEventListener('submit', async function (e) {
            e.preventDefault();
            clearErrors();

            const nameVal = form.querySelector('[name="name"]')?.value.trim();
            const emailVal = form.querySelector('[name="email"]')?.value.trim();
            const msgVal = form.querySelector('[name="message"]')?.value.trim();

            let hasClientErr = false;
            if (!nameVal) {
                const err = document.getElementById('err-name');
                if (err) {
                    err.textContent = 'Nama lengkap wajib diisi.';
                    err.classList.remove('hidden');
                }
                hasClientErr = true;
            }
            if (!emailVal || !emailVal.includes('@')) {
                const err = document.getElementById('err-email');
                if (err) {
                    err.textContent = 'Alamat email valid wajib diisi.';
                    err.classList.remove('hidden');
                }
                hasClientErr = true;
            }
            if (!msgVal) {
                const err = document.getElementById('err-message');
                if (err) {
                    err.textContent = 'Pesan Anda tidak boleh kosong.';
                    err.classList.remove('hidden');
                }
                hasClientErr = true;
            }

            if (hasClientErr) {
                showAlert('Silakan lengkapi bidang bertanda bintang sebelum mengirimkan pesan.', 'error');
                return;
            }

            setLoading(true);

            try {
                const csrfToken = await ensureCsrfToken();
                const formData = new FormData(form);
                if (csrfToken) {
                    formData.set('csrfmiddlewaretoken', csrfToken);
                }

                const response = await fetch(form.action, {
                    method: 'POST',
                    credentials: 'same-origin',
                    body: formData,
                    headers: {
                        'X-Requested-With': 'XMLHttpRequest',
                        Accept: 'application/json',
                        ...(csrfToken ? { 'X-CSRFToken': csrfToken } : {}),
                    },
                });

                const data = await response.json().catch(() => null);

                if (response.ok && data && data.success) {
                    form.classList.add('hidden');
                    if (successState) {
                        if (data.message && successMsg) {
                            successMsg.textContent = data.message;
                        }
                        successState.classList.remove('hidden');
                        successState.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
                    }
                    form.reset();
                } else if (response.status === 429) {
                    showAlert(
                        (data && (data.detail || data.message)) ||
                            'Terlalu banyak pengiriman dalam waktu singkat. Silakan coba lagi nanti.',
                        'error'
                    );
                } else if (data && data.errors) {
                    Object.entries(data.errors).forEach(([field, errMsgs]) => {
                        const errEl = document.getElementById(`err-${field}`);
                        if (errEl && Array.isArray(errMsgs) && errMsgs.length > 0) {
                            errEl.textContent = errMsgs[0];
                            errEl.classList.remove('hidden');
                        }
                    });
                    showAlert(data.message || 'Mohon periksa input formulir Anda.', 'error');
                } else {
                    showAlert(
                        'Terjadi kendala saat mengirim pesan. Silakan coba kembali atau hubungi via kontak langsung.',
                        'error'
                    );
                }
            } catch (networkErr) {
                showAlert('Koneksi jaringan terputus. Silakan periksa koneksi Anda dan coba kembali.', 'error');
            } finally {
                setLoading(false);
            }
        });

        resetBtn?.addEventListener('click', function () {
            successState?.classList.add('hidden');
            form.classList.remove('hidden');
            clearErrors();
            setLoading(false);
        });
    })();
})();
