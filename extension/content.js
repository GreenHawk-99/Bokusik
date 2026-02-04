/**
 * Bokusik Content Script
 * 
 * This script runs inside YouTube and YouTube Music pages.
 * It detects the current playing song and sends updates to the local companion app.
 */
(function() {
    // Stores the last sent data to avoid sending redundant updates
    let lastData = {
        song: null,
        artist: null,
        paused: null
    };

    let lastUpdateTime = 0;
    let isLastSentPaused = null;
    let isLastSentTrack = ''; // track unique identifier (song + artist)
    const UPDATE_INTERVAL_MS = 10000; // Update every 10 seconds if nothing else changed

    /**
     * Checks if the current tab is actually producing sound or playing.
     */
    function isProducingSound() {
        const media = document.querySelector('video') || document.querySelector('audio');
        if (!media) return false;
        
        // Check if it's playing and not muted
        const isPlaying = !!(media.currentTime > 0 && !media.paused && !media.ended && media.readyState > 2);
        const isMuted = media.muted || media.volume === 0;
        
        // Also consider the browser's tab audio indicator if available (not directly accessible, but we can check document.hidden)
        // If the tab is hidden and not playing, it definitely shouldn't take over.
        return isPlaying && !isMuted;
    }

    /**
     * Scrapes the current track information from the page.
     * Handles both YouTube and YouTube Music layouts.
     */
    function getTrackData() {
        const isMusic = window.location.hostname === 'music.youtube.com';
        const media = document.querySelector('video') || document.querySelector('audio');
        let song = '';
        let artist = '';
        let paused = true;

        if (isMusic) {
            // YouTube Music specific selectors
            song = document.querySelector('ytmusic-player-bar .title')?.innerText || '';
            let byline = document.querySelector('ytmusic-player-bar .byline')?.innerText || '';
            // YT Music byline format: "Artist • Album • Year" or with newlines
            // We only want the Artist (the first part)
            artist = byline.split(/[\n•]/)[0].trim();
            paused = document.querySelector('ytmusic-player-bar #play-pause-button')?.getAttribute('aria-label') === 'Play';
        } else {
            // Regular YouTube specific selectors
            song = document.querySelector('h1.ytd-video-primary-info-renderer')?.innerText || 
                   document.querySelector('.ytp-title-link')?.innerText || 
                   document.title.replace(' - YouTube', '');
            artist = document.querySelector('#upload-info .ytd-channel-name a')?.innerText || 
                     document.querySelector('.ytp-ce-channel-title')?.innerText || '';
            paused = media?.paused ?? true;
        }

        const data = {
            song: (song || '').trim(),
            artist: (artist || '').trim(),
            url: window.location.href,
            paused: !!paused,
            position_ms: media ? Math.floor(media.currentTime * 1000) : 0,
            duration_ms: (media && isFinite(media.duration)) ? Math.floor(media.duration * 1000) : null
        };

        return data;
    }

    /**
     * Checks for updates and sends them to the local server if something changed.
     */
    function sendUpdate() {
        chrome.storage.local.get({ rpcEnabled: true }, (result) => {
            if (!result.rpcEnabled) {
                // If RPC is disabled, we should clear presence if we were previously sending
                if (isLastSentPaused === false) {
                    console.log('Bokusik: RPC disabled, clearing presence');
                    fetch('http://127.0.0.1:5000/api/music', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json'
                        },
                        body: JSON.stringify({ paused: true, song: lastData.song, artist: lastData.artist })
                    }).then(() => {
                        isLastSentPaused = true;
                    }).catch(err => console.error('Bokusik: Error clearing presence', err));
                }
                return;
            }

            const data = getTrackData();
            const now = Date.now();
            const currentlyProducingSound = isProducingSound();
            const currentTrackId = data.song + ' - ' + data.artist;

            const trackChanged = currentTrackId !== isLastSentTrack;
            const stateChanged = data.paused !== lastData.paused;
            const intervalPassed = (now - lastUpdateTime) >= UPDATE_INTERVAL_MS;

            // If we are not producing sound (paused or muted):
            if (!currentlyProducingSound) {
                // Only send if this is the first time we've stopped (to clear presence)
                // or if the track changed while we were stopped (unlikely but possible)
                const wasProducingSound = isLastSentPaused === false;
                if (!wasProducingSound && isLastSentPaused !== null && !trackChanged) {
                    return;
                }
                // Ensure we send 'paused: true' even if it's just muted but still "playing" in YT's eyes
                data.paused = true;
            } else {
                // If we ARE producing sound, send update if track changed, state changed, or interval passed
                if (!trackChanged && !stateChanged && !intervalPassed) {
                    return;
                }
            }

            lastData = Object.assign({}, data);
            lastUpdateTime = now;
            isLastSentPaused = data.paused;
            isLastSentTrack = currentTrackId;

            console.log('Bokusik: Sending update', data);

            // Send a POST request to the local companion app
            fetch('http://127.0.0.1:5000/api/music', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(data)
            }).then(response => {
                if (!response.ok) {
                    console.error('Bokusik: Failed to update server', response.status);
                }
            }).catch(err => {
                console.error('Bokusik: Error connecting to local server. Is it running?', err);
            });
        });
    }

    // Check for music updates every 2 seconds
    setInterval(sendUpdate, 2000);
})();
