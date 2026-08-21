(() => {
  const sidebar = document.getElementById('sidebar');
  const mobileMenu = document.getElementById('mobileMenu');
  if (mobileMenu && sidebar) {
    mobileMenu.addEventListener('click', () => sidebar.classList.toggle('open'));
  }

  const zone = document.getElementById('dropZone');
  const input = document.getElementById('fileInput');
  const title = document.getElementById('fileTitle');
  const subtitle = document.getElementById('fileSubtitle');

  const showFile = (file) => {
    if (!file || !title || !subtitle) return;
    title.textContent = file.name;
    subtitle.textContent = `${(file.size / 1024 / 1024).toFixed(2)} MB · pronto para validar`;
    zone?.classList.add('has-file');
  };

  if (zone && input) {
    ['dragenter', 'dragover'].forEach(eventName => {
      zone.addEventListener(eventName, (event) => {
        event.preventDefault();
        zone.classList.add('dragging');
      });
    });
    ['dragleave', 'drop'].forEach(eventName => {
      zone.addEventListener(eventName, (event) => {
        event.preventDefault();
        zone.classList.remove('dragging');
      });
    });
    zone.addEventListener('drop', (event) => {
      const files = event.dataTransfer?.files;
      if (files?.length) {
        input.files = files;
        showFile(files[0]);
      }
    });
    input.addEventListener('change', () => showFile(input.files?.[0]));
  }

  const uploadForm = document.getElementById('uploadForm');
  const uploadButton = document.getElementById('uploadButton');
  if (uploadForm && uploadButton) {
    uploadForm.addEventListener('submit', () => {
      uploadButton.disabled = true;
      uploadButton.textContent = 'Validando…';
    });
  }
})();
