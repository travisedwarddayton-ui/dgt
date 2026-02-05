// Quick fix: Add this to ensure map view resets properly
if (typeof window !== 'undefined') {
    window.resetMapView = function() {
        if (analyticsMap) {
            analyticsMap.setView([40.4637, -3.7492], 6);
            setTimeout(() => {
                analyticsMap.invalidateSize();
            }, 100);
        }
    };
}
