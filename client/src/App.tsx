import { Routes, Route } from 'wouter';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import Dashboard from './pages/Dashboard';
import DeviceSetup from './pages/DeviceSetup';

const queryClient = new QueryClient();

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <div className="min-h-screen bg-gradient-to-br from-purple-900 via-blue-900 to-indigo-900">
        <Routes>
          <Route path="/" component={Dashboard} />
          <Route path="/setup" component={DeviceSetup} />
        </Routes>
      </div>
    </QueryClientProvider>
  );
}

export default App;