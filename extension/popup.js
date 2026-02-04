document.addEventListener('DOMContentLoaded', () => {
    const toggle = document.getElementById('rpc-toggle');
    const statusText = document.getElementById('status');

    // Load current state
    chrome.storage.local.get({ rpcEnabled: true }, (result) => {
        toggle.checked = result.rpcEnabled;
        updateStatusText(result.rpcEnabled);
    });

    // Handle toggle change
    toggle.addEventListener('change', () => {
        const isEnabled = toggle.checked;
        chrome.storage.local.set({ rpcEnabled: isEnabled }, () => {
            updateStatusText(isEnabled);
        });
    });

    function updateStatusText(isEnabled) {
        statusText.innerText = isEnabled ? 'Enabled' : 'Disabled';
        statusText.style.color = isEnabled ? '#5865F2' : '#666';
    }
});
