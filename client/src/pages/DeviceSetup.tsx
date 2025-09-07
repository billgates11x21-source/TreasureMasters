import { useState } from 'react';
import { useMutation } from '@tanstack/react-query';
import { Smartphone, Download, Settings, CheckCircle } from 'lucide-react';
import { DeviceInfo } from '@shared/schema';

function DeviceSetup() {
  const [deviceInfo, setDeviceInfo] = useState({
    deviceId: '',
    screenWidth: 0,
    screenHeight: 0,
  });

  const registerDevice = useMutation({
    mutationFn: async (device: DeviceInfo) => {
      const response = await fetch('/api/devices/register', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(device),
      });
      if (!response.ok) throw new Error('Failed to register device');
      return response.json();
    },
  });

  const handleRegister = () => {
    const device: DeviceInfo = {
      ...deviceInfo,
      isConnected: true,
      lastSeen: new Date().toISOString(),
    };
    
    registerDevice.mutate(device);
    localStorage.setItem('deviceId', device.deviceId);
  };

  return (
    <div className="container mx-auto px-4 py-8 max-w-2xl">
      <div className="text-center mb-8">
        <h1 className="text-4xl font-bold text-white mb-2">📱 Device Setup</h1>
        <p className="text-blue-200">Connect your mobile device to the treasure bot</p>
      </div>

      <div className="bg-white/10 backdrop-blur-lg rounded-xl p-8">
        <div className="space-y-6">
          {/* Step 1 */}
          <div className="flex items-start gap-4">
            <div className="bg-blue-600 text-white rounded-full w-8 h-8 flex items-center justify-center font-bold">1</div>
            <div>
              <h3 className="text-xl font-bold text-white">Download Companion App</h3>
              <p className="text-gray-300 mb-4">Install the automation helper on your mobile device</p>
              <button className="flex items-center gap-2 bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-lg">
                <Download className="w-4 h-4" />
                Download APK
              </button>
            </div>
          </div>

          {/* Step 2 */}
          <div className="flex items-start gap-4">
            <div className="bg-blue-600 text-white rounded-full w-8 h-8 flex items-center justify-center font-bold">2</div>
            <div>
              <h3 className="text-xl font-bold text-white">Enable Permissions</h3>
              <p className="text-gray-300">Grant accessibility and overlay permissions for automation</p>
            </div>
          </div>

          {/* Step 3 */}
          <div className="flex items-start gap-4">
            <div className="bg-blue-600 text-white rounded-full w-8 h-8 flex items-center justify-center font-bold">3</div>
            <div className="flex-1">
              <h3 className="text-xl font-bold text-white">Register Device</h3>
              <p className="text-gray-300 mb-4">Enter your device information</p>
              
              <div className="space-y-4">
                <input
                  type="text"
                  placeholder="Device ID (e.g., my-phone)"
                  value={deviceInfo.deviceId}
                  onChange={(e) => setDeviceInfo({...deviceInfo, deviceId: e.target.value})}
                  className="w-full px-4 py-2 bg-white/10 border border-white/20 rounded-lg text-white placeholder-gray-400"
                  data-testid="input-device-id"
                />
                
                <div className="grid grid-cols-2 gap-4">
                  <input
                    type="number"
                    placeholder="Screen Width"
                    value={deviceInfo.screenWidth || ''}
                    onChange={(e) => setDeviceInfo({...deviceInfo, screenWidth: parseInt(e.target.value) || 0})}
                    className="px-4 py-2 bg-white/10 border border-white/20 rounded-lg text-white placeholder-gray-400"
                    data-testid="input-screen-width"
                  />
                  
                  <input
                    type="number"
                    placeholder="Screen Height"
                    value={deviceInfo.screenHeight || ''}
                    onChange={(e) => setDeviceInfo({...deviceInfo, screenHeight: parseInt(e.target.value) || 0})}
                    className="px-4 py-2 bg-white/10 border border-white/20 rounded-lg text-white placeholder-gray-400"
                    data-testid="input-screen-height"
                  />
                </div>
                
                <button
                  onClick={handleRegister}
                  disabled={!deviceInfo.deviceId || !deviceInfo.screenWidth || !deviceInfo.screenHeight}
                  className="w-full bg-green-600 hover:bg-green-700 disabled:bg-gray-600 text-white px-4 py-2 rounded-lg font-semibold"
                  data-testid="button-register"
                >
                  Register Device
                </button>
              </div>
            </div>
          </div>

          {registerDevice.isSuccess && (
            <div className="flex items-center gap-2 text-green-400 bg-green-400/10 px-4 py-2 rounded-lg">
              <CheckCircle className="w-5 h-5" />
              Device registered successfully! You can now return to the dashboard.
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default DeviceSetup;