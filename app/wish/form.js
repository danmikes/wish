document.addEventListener('DOMContentLoaded', function() {
  function getDomain(url) {
    try {
      const urlParts = new URL(url);
      let hostname = urlParts.hostname.replace('www.', '');
      const lastDotIndex = hostname.lastIndexOf('.');
      return lastDotIndex !== -1 ? hostname.substring(0, lastDotIndex) : hostname;
    } catch (e) {
      return '';
    }
  }

  function formatPrice(price) {
    const num = parseFloat(price);
    if (isNaN(num)) return '';
    return `€${num.toFixed(2)}`;
  }

  const wishForm = document.getElementById('wish-form');
  const descriptionInput = document.getElementById('description-input');
  const descriptionPreview = document.getElementById('description-preview');
  const urlInput = document.getElementById('url-input');
  const urlPreview = document.getElementById('url-preview');
  const priceInput = document.getElementById('price-input');
  const pricePreview = document.getElementById('price-preview');
  const fileName = document.getElementById('file-name');
  const imageInput = document.getElementById('image-input');
  const imagePreview = document.getElementById('image-preview');
  const addBtn = document.getElementById('add-image-btn');
  const deleteBtn = document.getElementById('delete-image-btn');
  const cancelBtn = document.getElementById('cancel-btn');
  const markedForDeletionInput = document.getElementById('marked_for_deletion');

  // Values provided by the template via data- attributes on the form
  const wishesUrl = wishForm.dataset.wishesUrl || '/';
  let currentImage = wishForm.dataset.currentImage || null;

  let addedImages = [];
  let markedForDeletion = [];
  let isDirty = false;

  function leave() {
    if (isDirty && !confirm('Discard unsaved changes?')) {
      return;
    }
    window.location.href = wishesUrl;
  }

  // Escape and Cancel both go back to the wishes list
  document.addEventListener('keydown', function(e) {
    if (e.key === 'Escape') {
      leave();
    }
  });

  cancelBtn.addEventListener('click', leave);

  // Don't warn when the form is actually submitted
  wishForm.addEventListener('submit', function() {
    isDirty = false;
  });

  // Initial previews
  descriptionPreview.innerText = descriptionInput.value;

  const initialUrl = urlInput.value;
  urlPreview.href = initialUrl;
  urlPreview.innerText = getDomain(initialUrl);

  pricePreview.innerText = formatPrice(priceInput.value);

  // Live previews
  descriptionInput.addEventListener('input', function() {
    isDirty = true;
    descriptionPreview.innerText = this.value;
  });

  urlInput.addEventListener('input', function() {
    isDirty = true;
    const url = this.value;
    urlPreview.href = url;
    urlPreview.innerText = getDomain(url);
  });

  priceInput.addEventListener('input', function() {
    isDirty = true;
    pricePreview.innerText = formatPrice(this.value);
  });

  priceInput.addEventListener('change', function() {
    pricePreview.innerText = formatPrice(this.value);
  });

  // Image handling
  addBtn.addEventListener('click', function() {
    imageInput.click();
  });

  imageInput.addEventListener('change', function() {
    const file = this.files[0];
    if (file) {
      const reader = new FileReader();
      reader.onload = function(event) {
        isDirty = true;
        imagePreview.src = event.target.result;
        fileName.value = file.name;
        deleteBtn.removeAttribute('disabled');

        // A new image replaces any earlier deletion request
        if (markedForDeletionInput) {
          markedForDeletionInput.value = 'false';
        }

        addedImages.push({
          name: file.name,
          dataUrl: event.target.result,
        });

        markedForDeletion = markedForDeletion.filter(img => img.name !== file.name);
      };
      reader.readAsDataURL(file);
    } else {
      console.log('No file selected');
    }
  });

  deleteBtn.addEventListener('click', function() {
    if (confirm('Delete image?')) {
      // Look up the added image BEFORE clearing the file name
      const name = fileName.value;
      const index = addedImages.findIndex(img => img.name === name);
      if (index > -1) {
        addedImages.splice(index, 1);
      }

      isDirty = true;
      currentImage = null;
      imagePreview.src = '';
      fileName.value = '';
      deleteBtn.setAttribute('disabled', true);

      if (markedForDeletionInput) {
        markedForDeletionInput.value = 'true';
      }

      imageInput.value = '';
    }
  });
});
