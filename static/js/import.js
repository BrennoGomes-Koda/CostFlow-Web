document.addEventListener("DOMContentLoaded", () => {
    const dropZone = document.getElementById("drop-zone");
    const input = document.getElementById("file-input");
    const selected = document.getElementById("selected-file");
    const name = document.getElementById("selected-file-name");
    const size = document.getElementById("selected-file-size");
    const removeButton = document.getElementById("remove-file");

    if (!dropZone || !input) return;

    const renderFile = (file) => {
        if (!file) return;
        name.textContent = file.name;
        size.textContent = `${(file.size / 1024 / 1024).toFixed(2)} MB`;
        selected.classList.remove("hidden");
        dropZone.classList.add("has-file");
    };

    input.addEventListener("change", () => renderFile(input.files[0]));

    ["dragenter", "dragover"].forEach((eventName) => {
        dropZone.addEventListener(eventName, (event) => {
            event.preventDefault();
            dropZone.classList.add("dragging");
        });
    });

    ["dragleave", "drop"].forEach((eventName) => {
        dropZone.addEventListener(eventName, (event) => {
            event.preventDefault();
            dropZone.classList.remove("dragging");
        });
    });

    dropZone.addEventListener("drop", (event) => {
        const files = event.dataTransfer.files;
        if (!files.length) return;
        const transfer = new DataTransfer();
        transfer.items.add(files[0]);
        input.files = transfer.files;
        renderFile(files[0]);
    });

    removeButton?.addEventListener("click", () => {
        input.value = "";
        selected.classList.add("hidden");
        dropZone.classList.remove("has-file");
    });
});
