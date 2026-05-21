'use client';

import { useState, useEffect } from 'react';

export default function Home() {
  const [farms, setFarms] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    const fetchFarms = async () => {
      try {
        // Determine API URL based on environment
        // In Docker: use backend service name
        // In localhost: use localhost
        const isLocalhost = typeof window !== 'undefined' && 
          (window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1');
        
        const apiUrl = isLocalhost ? 'http://localhost:8000' : 'http://localhost:8000';
        const res = await fetch(`${apiUrl}/api/v1/farms`);
        
        if (!res.ok) throw new Error(`HTTP ${res.status}: Failed to fetch farms`);
        const data = await res.json();
        setFarms(data);
      } catch (err) {
        console.error('Fetch error:', err);
        setError('Unable to connect to backend API');
      } finally {
        setLoading(false);
      }
    };

    fetchFarms();
  }, []);

  return (
    <div className="p-10">
      <h1 className="text-3xl font-bold mb-5">
        Farm AI Dashboard
      </h1>

      {loading && <p className="text-gray-500">Loading...</p>}
      {error && <p className="text-red-500">{error}</p>}

      {farms.length > 0 ? (
        <div className="grid grid-cols-3 gap-4">
          {farms.map((farm: any) => (
            <div
              key={farm.id}
              className="border p-5 rounded-xl"
            >
              <h2 className="font-bold">
                {farm.name}
              </h2>
              <p>{farm.location}</p>
              <p>
                {farm.total_chicken} chickens
              </p>
            </div>
          ))}
        </div>
      ) : (
        !loading && <p className="text-gray-500">No farms available</p>
      )}
    </div>
  );
}