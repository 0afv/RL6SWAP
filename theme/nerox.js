document.addEventListener('DOMContentLoaded', () => {
  const nav = document.querySelector('.nav-links');
  const main = document.querySelector('.main-wrap main');
  const footer = document.querySelector('.sidebar-footer');
  if (!nav || !main) return;

  const homeLink = document.createElement('div');
  homeLink.className = 'nav-item';
  homeLink.dataset.tab = 'nerox-home-tab';
  homeLink.textContent = 'Accueil';
  nav.prepend(homeLink);

  const home = document.createElement('section');
  home.id = 'nerox-home-tab';
  home.className = 'tab-content';
  home.innerHTML = `
    <div class="nerox-hero">
      <div>
        <div class="nerox-eyebrow">Nerox6Swap</div>
        <h1>Ton garage, tes choix.</h1>
        <p>Personnalise ton expérience Rocket League, prépare tes configurations et retrouve tes réglages au même endroit.</p>
        <div class="nerox-actions">
          <button type="button" class="nerox-button" data-nerox-tab="swapper-tab">Explorer les objets</button>
          <button type="button" class="nerox-button secondary" data-nerox-tab="ranks-tab">Rang visuel</button>
        </div>
      </div>
      <div class="nerox-hero-mark nerox-hero-logo"><img src="nerox-logo.svg" alt="Nerox6Swap"></div>
    </div>
    <div class="nerox-section" id="nerox-suggestions">
      <div class="nerox-section-header">
        <h2>À découvrir</h2>
        <button type="button" class="nerox-quiet" id="nerox-hide-suggestions">Ne plus afficher</button>
      </div>
      <div class="nerox-grid">
        <div class="nerox-card">
          <span class="nerox-card-tag">Carrosserie</span>
          <strong>Fennec · Blanc titane</strong>
          <p>Découvre les variantes de peinture disponibles depuis le catalogue.</p>
          <button type="button" class="nerox-button secondary" data-nerox-tab="swapper-tab">Voir les objets</button>
        </div>
        <div class="nerox-card">
          <span class="nerox-card-tag">Carrosserie</span>
          <strong>Octane · Noir</strong>
          <p>Explore les carrosseries et leurs couleurs dans ton garage.</p>
          <button type="button" class="nerox-button secondary" data-nerox-tab="swapper-tab">Voir les objets</button>
        </div>
        <div class="nerox-card">
          <span class="nerox-card-tag">Configurations</span>
          <strong>Presets</strong>
          <p>Retrouve les configurations sauvegardées et applique-les depuis l'onglet objets.</p>
          <button type="button" class="nerox-button secondary" data-nerox-tab="swapper-tab">Ouvrir les presets</button>
        </div>
      </div>
    </div>
    <div class="nerox-disclaimer">Les suggestions ouvrent le catalogue existant. Elles n'appliquent aucune modification automatiquement et ne garantissent pas qu'une variante précise puisse être générée.</div>
  `;
  main.prepend(home);
  const launch = document.createElement('button');
  launch.type = 'button';
  launch.className = 'nerox-button';
  launch.textContent = 'Lancer Rocket League';
  launch.addEventListener('click', async () => {
    launch.disabled = true;
    try {
      await window.__TAURI__.core.invoke('nerox_launch_game');
      launch.textContent = 'Lancement demandé à Epic Games';
    } catch (error) {
      alert(String(error));
    } finally {
      launch.disabled = false;
    }
  });
  home.querySelector('.nerox-actions').prepend(launch);


  const suggestions = home.querySelector('#nerox-suggestions');
  const showSuggestions = () => {
    suggestions.hidden = localStorage.getItem('nerox-hide-suggestions') === 'yes';
  };
  showSuggestions();
  home.querySelector('#nerox-hide-suggestions').addEventListener('click', () => {
    localStorage.setItem('nerox-hide-suggestions', 'yes');
    showSuggestions();
  });

  const settings = document.querySelector('#settings-modal .modal');
  if (settings) {
    const restore = document.createElement('button');
    restore.type = 'button';
    restore.className = 'nerox-button secondary';
    restore.textContent = 'Réafficher les suggestions';
    restore.style.marginTop = '12px';
    restore.addEventListener('click', () => {
      localStorage.removeItem('nerox-hide-suggestions');
      showSuggestions();
    });
    settings.append(restore);
  }

  home.querySelectorAll('[data-nerox-tab]').forEach(button => {
    button.addEventListener('click', () => {
      const target = nav.querySelector('[data-tab="' + button.dataset.neroxTab + '"]');
      if (!target) return;
      target.click();
      home.classList.remove('active');
      homeLink.classList.remove('active');
    });
  });

  homeLink.addEventListener('click', () => {
    nav.querySelectorAll('.nav-item').forEach(item => item.classList.remove('active'));
    main.querySelectorAll('.tab-content').forEach(tab => tab.classList.remove('active'));
    homeLink.classList.add('active');
    home.classList.add('active');
  });

  nav.querySelectorAll('.nav-item').forEach(item => {
    if (item !== homeLink) {
      item.addEventListener('click', () => {
        home.classList.remove('active');
        homeLink.classList.remove('active');
      });
    }
  });

  if (footer) {
    const donation = document.createElement('a');
    donation.className = 'nerox-donate';
    donation.textContent = 'Soutenir les projets';
    donation.href = 'https://www.paypal.com/paypalme/6kwizzy';
    donation.target = '_blank';
    donation.rel = 'noopener noreferrer';
    donation.addEventListener('click', async event => {
      event.preventDefault();
      try {
        await window.__TAURI__.core.invoke('plugin:shell|open', { path: donation.href });
      } catch (error) {
        console.error(error);
        alert('Impossible d’ouvrir PayPal. Adresse : ' + donation.href);
      }
    });
    footer.prepend(donation);
  }


  const swapper = document.querySelector('#swapper-tab');
  const catalog = document.querySelector('#spawner-pane');
  const search = document.querySelector('#catalog-search-input');
  const category = document.querySelector('#catalog-category-select');
  const paint = document.querySelector('#catalog-paint-select');

  if (catalog && search && category) {
    const quick = document.createElement('div');
    quick.className = 'nerox-quick';
    quick.innerHTML = `
      <div>
        <div class="nerox-quick-title">Recherche rapide</div>
        <small>Retrouve une carrosserie ou un objet sans parcourir toute la liste.</small>
      </div>
      <div class="nerox-quick-actions">
        <button type="button" class="nerox-chip" data-nerox-search="Fennec">Fennec</button>
        <button type="button" class="nerox-chip" data-nerox-search="Octane">Octane</button>
        <button type="button" class="nerox-chip" data-nerox-search="Dominus">Dominus</button>
        <button type="button" class="nerox-chip" data-nerox-search="">Tout voir</button>
      </div>
    `;
    catalog.prepend(quick);
    quick.querySelectorAll('[data-nerox-search]').forEach(button => {
      button.addEventListener('click', () => {
        category.value = button.dataset.neroxSearch ? 'Body' : 'All';
        category.dispatchEvent(new Event('change', {bubbles:true}));
        search.value = button.dataset.neroxSearch;
        search.dispatchEvent(new Event('input', {bubbles:true}));
        search.focus();
      });
    });
    const tip = document.createElement('p');
    tip.className = 'nerox-tip';
    tip.innerHTML = 'Choisis une catégorie, un objet et sa peinture avant de lancer une action. <kbd>Ctrl</kbd> + <kbd>K</kbd> pour rechercher.';
    quick.after(tip);
  }

  if (swapper && paint) {
    const hint = document.createElement('p');
    hint.className = 'nerox-tip';
    hint.textContent = 'Les couleurs dépendent des variantes réellement prises en charge par le jeu et le moteur.';
    const toolbar = swapper.querySelector('.catalog-toolbar');
    if (toolbar) toolbar.after(hint);
  }

  document.addEventListener('keydown', event => {
    if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === 'k' && search) {
      event.preventDefault();
      const tab = nav.querySelector('[data-tab="swapper-tab"]');
      if (tab) tab.click();
      const pane = swapper?.querySelector('[data-subtab="spawner-pane"]');
      if (pane) pane.click();
      search.focus();
      search.select();
    }
  });


  const symbols = {
    home:'⌂',box:'◇',equip:'≡',title:'▤',rank:'✧',name:'♙',texture:'▧',
    map:'▣',friend:'♧',track:'⌁',overlay:'▱',more:'⋯',launch:'▷',
    console:'▣',update:'↓',profile:'◉',donate:'♡',settings:'⚙',
    camera:'◫',misc:'⋯'
  };
  const entries = [
    ['nerox-home-tab','Accueil','home'],
    ['swapper-tab','Objets','box'],
    ['swapper-tab','Équiper','equip','swaps-pane'],
    ['titles-tab','Titres','title'],
    ['ranks-tab','Rang visuel','rank'],
    ['customization-tab','Nom visuel','name','custom-names-pane'],
    ['customization-tab','Textures','texture'],
    ['maps-tab','Cartes Workshop','map'],
    ['tracker-tab','Suivi','track'],
    ['tracker-tab','Superpositions','overlay'],
    ['misc-tab','Autres options','more'],
    ['camera-tab','Caméra','camera']
  ];
  const existing = Array.from(nav.querySelectorAll('.nav-item'));
  const originals = new Map(existing.map(item => [item.dataset.tab,item]));
  const links = [];
  nav.replaceChildren();
  entries.forEach(([tab,label,icon,pane]) => {
    if (!document.getElementById(tab)) return;
    const item = pane ? document.createElement('div') : originals.get(tab) || document.createElement('div');
    item.className = 'nav-item nerox-nav-item';
    item.dataset.tab = tab;
    item.dataset.neroxLabel = label;
    item.removeAttribute('data-i18n');
    item.innerHTML = '<span class="nerox-nav-icon" aria-hidden="true">' + symbols[icon] + '</span><span class="nerox-nav-label">' + label + '</span>';
    if (pane || item !== originals.get(tab)) {
      item.addEventListener('click', () => {
        const parent = originals.get(tab);
        if (parent && parent !== item) parent.click();
        if (pane) document.querySelector('[data-subtab="' + pane + '"]')?.click();
      });
    }
    nav.append(item);
    links.push(item);
  });
  nav.addEventListener('click', event => {
    const item = event.target.closest('.nerox-nav-item');
    if (!item) return;
    links.forEach(link => link.classList.remove('active'));
    item.classList.add('active');
  });
  const settingsBtn = document.getElementById('settings-btn');
  if (settingsBtn) {
    settingsBtn.removeAttribute('data-i18n');
    settingsBtn.classList.add('nerox-nav-item');
    settingsBtn.innerHTML = '<span class="nerox-nav-icon" aria-hidden="true">⚙</span><span class="nerox-nav-label">Paramètres</span>';
  }
  const siteBtn = document.getElementById('website-btn');
  if (siteBtn) {
    siteBtn.removeAttribute('data-i18n');
    siteBtn.classList.add('nerox-nav-item');
    siteBtn.innerHTML = '<span class="nerox-nav-icon" aria-hidden="true">↗</span><span class="nerox-nav-label">Discord</span>';
    siteBtn.setAttribute('role', 'link');
    siteBtn.setAttribute('tabindex', '0');
    const openDiscord = async event => {
      event.preventDefault();
      event.stopImmediatePropagation();
      try {
        await window.__TAURI__.core.invoke('plugin:shell|open', { path: 'https://discord.gg/NPYcZQq3A' });
      } catch (error) {
        console.error(error);
        alert('Impossible d’ouvrir Discord. Adresse : https://discord.gg/NPYcZQq3A');
      }
    };
    const discordBtn = siteBtn.cloneNode(true);
    siteBtn.replaceWith(discordBtn);
    discordBtn.addEventListener('click', openDiscord);
    discordBtn.addEventListener('keydown', event => {
      if (event.key === 'Enter' || event.key === ' ') openDiscord(event);
    });
  }
  const donate = footer?.querySelector('.nerox-donate');
  if (donate) donate.innerHTML = '<span class="nerox-nav-icon" aria-hidden="true">♡</span><span>Soutenir le projet</span>';

  const settingsModal = document.querySelector('#settings-modal .modal');
  if (settingsModal) {
    const panel = document.createElement('div');
    panel.className = 'nerox-theme-settings settings-group';
    panel.innerHTML = `
      <div class="nerox-theme-heading">Apparence</div>
      <label for="nerox-theme-mode">Thème</label>
      <select id="nerox-theme-mode">
        <option value="dark">Sombre</option>
        <option value="light">Clair</option>
      </select>
      <label>Couleur principale du launcher</label>
      <div class="nerox-colors" role="group" aria-label="Couleur principale">
        <button type="button" data-nerox-color="green" aria-label="Vert" title="Vert"></button>
        <button type="button" data-nerox-color="blue" aria-label="Bleu" title="Bleu"></button>
        <button type="button" data-nerox-color="red" aria-label="Rouge" title="Rouge"></button>
        <button type="button" data-nerox-color="yellow" aria-label="Jaune" title="Jaune"></button>
        <button type="button" data-nerox-color="purple" aria-label="Violet" title="Violet"></button>
      </div>
    `;
    settingsModal.querySelector('.modal-header')?.after(panel);
    const second = document.createElement('div');
    second.className = 'nerox-theme-settings settings-group';
    second.innerHTML = panel.innerHTML
      .replace('Apparence', 'Couleurs des détails')
      .replace(/<label for="nerox-theme-mode">[\s\S]*?<\/select>/, '')
      .replace('Couleur principale du launcher', 'Couleur des icônes et sélections')
      .replaceAll('data-nerox-color', 'data-nerox-detail')
      .replace('Couleur principale', 'Couleur des détails');
    panel.after(second);

    const mode = panel.querySelector('#nerox-theme-mode');
    const apply = () => {
      const theme = localStorage.getItem('nerox-theme') || 'dark';
      const accent = localStorage.getItem('nerox-accent') || 'green';
      const detail = localStorage.getItem('nerox-detail') || 'green';
      document.documentElement.dataset.neroxTheme = theme;
      document.documentElement.dataset.neroxAccent = accent;
      document.documentElement.dataset.neroxDetail = detail;
      mode.value = theme;
      second.querySelectorAll('[data-nerox-detail]').forEach(button => button.setAttribute('aria-pressed', String(button.dataset.neroxDetail === detail)));
      panel.querySelectorAll('[data-nerox-color]').forEach(button => {
        button.setAttribute('aria-pressed', String(button.dataset.neroxColor === accent));
      });
    };
    mode.addEventListener('change', () => {
      localStorage.setItem('nerox-theme', mode.value);
      apply();
    });
    panel.querySelectorAll('[data-nerox-color]').forEach(button => button.addEventListener('click', () => {
      localStorage.setItem('nerox-accent', button.dataset.neroxColor);
      apply();
    }));
    second.querySelectorAll('[data-nerox-detail]').forEach(button => button.addEventListener('click', () => {
      localStorage.setItem('nerox-detail', button.dataset.neroxDetail);
      apply();
    }));
    apply();
  }

  homeLink.click();
});
