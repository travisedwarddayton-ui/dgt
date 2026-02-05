// Hotfix for map centering issue
// Add this after map initialization to ensure proper view

(function() {
    // Wait for map to be available
    const checkMap = setInterval(() => {
        if (typeof analyticsMap !== 'undefined' && analyticsMap !== null) {
            console.log('🔧 Applying map hotfix...');
            
            // Force center on Spain
            analyticsMap.setView([40.4637, -3.7492], 6);
            
            // Recalculate size
            setTimeout(() => {
                analyticsMap.invalidateSize();
                console.log('✅ Map view reset to Spain');
            }, 200);
            
            // Add reset button
            const resetBtn = document.createElement('button');
            resetBtn.textContent = '🔄 Reset View';
            resetBtn.style.cssText = 'position: absolute; bottom: 80px; left: 20px; z-index: 1000; background: white; padding: 10px 15px; border-radius: 6px; border: 2px solid #3b82f6; color: #3b82f6; cursor: pointer; font-weight: 600; box-shadow: 0 2px 6px rgba(0,0,0,0.3);';
            resetBtn.onclick = function() {
                analyticsMap.setView([40.4637, -3.7492], 6);
                setTimeout(() => analyticsMap.invalidateSize(), 100);
            };
            
            const mapContainer = document.getElementById('mapContainer');
            if (mapContainer) {
                mapContainer.appendChild(resetBtn);
            }
            
            clearInterval(checkMap);
        }
    }, 500);
    
    // Stop checking after 10 seconds
    setTimeout(() => clearInterval(checkMap), 10000);
})();
