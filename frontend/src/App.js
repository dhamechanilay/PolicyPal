import React, { useState, useEffect } from 'react';
import './App.css';
import axios from 'axios';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

// Notification component for browser notifications
const NotificationManager = ({ onNotificationClick }) => {
  useEffect(() => {
    // Request notification permission on component mount
    if ('Notification' in window && Notification.permission === 'default') {
      Notification.requestPermission();
    }

    // Check for pending notifications every minute
    const checkNotifications = async () => {
      try {
        const response = await axios.get(`${API}/notifications/pending`);
        const notifications = response.data;
        
        notifications.forEach(notification => {
          if (Notification.permission === 'granted') {
            const browserNotification = new Notification(notification.title, {
              body: notification.message,
              icon: '/favicon.ico',
              tag: notification.id,
            });

            browserNotification.onclick = () => {
              window.focus();
              onNotificationClick(notification);
              browserNotification.close();
            };
          }
        });
      } catch (error) {
        console.error('Error checking notifications:', error);
      }
    };

    // Check immediately and then every 5 minutes
    checkNotifications();
    const interval = setInterval(checkNotifications, 5 * 60 * 1000);

    return () => clearInterval(interval);
  }, [onNotificationClick]);

  return null; // This component doesn't render anything visible
};

// Policy Form Component
const PolicyForm = ({ policy, onSave, onCancel }) => {
  const [formData, setFormData] = useState(
    policy || {
      policy_number: '',
      provider: '',
      start_date: '',
      end_date: '',
      premium_frequency: 'monthly',
      premium_amount: '',
      grace_period_days: 30,
      payment_portal_url: ''
    }
  );

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      if (policy) {
        await axios.put(`${API}/policies/${policy.id}`, formData);
      } else {
        await axios.post(`${API}/policies`, formData);
      }
      onSave();
    } catch (error) {
      console.error('Error saving policy:', error);
      alert('Error saving policy. Please try again.');
    }
  };

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-lg p-6 w-full max-w-md max-h-screen overflow-y-auto">
        <h2 className="text-xl font-bold mb-4">
          {policy ? 'Edit Policy' : 'Add New Policy'}
        </h2>
        
        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-sm font-medium mb-1">Policy Number</label>
            <input
              type="text"
              required
              value={formData.policy_number}
              onChange={(e) => setFormData({ ...formData, policy_number: e.target.value })}
              className="w-full border rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>

          <div>
            <label className="block text-sm font-medium mb-1">Provider</label>
            <input
              type="text"
              required
              value={formData.provider}
              onChange={(e) => setFormData({ ...formData, provider: e.target.value })}
              className="w-full border rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500"
              placeholder="e.g., LIC, HDFC Life, Bajaj Allianz"
            />
          </div>

          <div>
            <label className="block text-sm font-medium mb-1">Start Date</label>
            <input
              type="date"
              required
              value={formData.start_date}
              onChange={(e) => setFormData({ ...formData, start_date: e.target.value })}
              className="w-full border rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>

          <div>
            <label className="block text-sm font-medium mb-1">End Date</label>
            <input
              type="date"
              required
              value={formData.end_date}
              onChange={(e) => setFormData({ ...formData, end_date: e.target.value })}
              className="w-full border rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>

          <div>
            <label className="block text-sm font-medium mb-1">Premium Frequency</label>
            <select
              value={formData.premium_frequency}
              onChange={(e) => setFormData({ ...formData, premium_frequency: e.target.value })}
              className="w-full border rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
              <option value="monthly">Monthly</option>
              <option value="quarterly">Quarterly</option>
              <option value="half_yearly">Half Yearly</option>
              <option value="yearly">Yearly</option>
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium mb-1">Premium Amount (₹)</label>
            <input
              type="number"
              required
              step="0.01"
              value={formData.premium_amount}
              onChange={(e) => setFormData({ ...formData, premium_amount: parseFloat(e.target.value) })}
              className="w-full border rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>

          <div>
            <label className="block text-sm font-medium mb-1">Grace Period (Days)</label>
            <input
              type="number"
              value={formData.grace_period_days}
              onChange={(e) => setFormData({ ...formData, grace_period_days: parseInt(e.target.value) })}
              className="w-full border rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>

          <div>
            <label className="block text-sm font-medium mb-1">Payment Portal URL</label>
            <input
              type="url"
              value={formData.payment_portal_url}
              onChange={(e) => setFormData({ ...formData, payment_portal_url: e.target.value })}
              className="w-full border rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500"
              placeholder="https://..."
            />
          </div>

          <div className="flex space-x-2">
            <button
              type="submit"
              className="flex-1 bg-blue-600 text-white py-2 rounded-md hover:bg-blue-700 transition"
            >
              {policy ? 'Update' : 'Add'} Policy
            </button>
            <button
              type="button"
              onClick={onCancel}
              className="flex-1 bg-gray-300 text-gray-700 py-2 rounded-md hover:bg-gray-400 transition"
            >
              Cancel
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

// Premium History Component
const PremiumHistory = ({ policy, onClose }) => {
  const [premiums, setPremiums] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchPremiums();
  }, []);

  const fetchPremiums = async () => {
    try {
      const response = await axios.get(`${API}/policies/${policy.id}/premiums`);
      setPremiums(response.data);
    } catch (error) {
      console.error('Error fetching premiums:', error);
    } finally {
      setLoading(false);
    }
  };

  const markPremiumPaid = async (premiumId) => {
    try {
      await axios.put(`${API}/premiums/${premiumId}/pay`);
      fetchPremiums(); // Refresh the list
      // Also refresh parent component data
      window.location.reload();
    } catch (error) {
      console.error('Error marking premium as paid:', error);
      alert('Error updating payment status');
    }
  };

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString('en-IN');
  };

  const getStatusColor = (status) => {
    switch (status) {
      case 'paid': return 'bg-green-100 text-green-800';
      case 'pending': return 'bg-yellow-100 text-yellow-800';
      case 'overdue': return 'bg-red-100 text-red-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  const getPremiumStatus = (premium) => {
    if (premium.payment_status === 'paid') return 'paid';
    const dueDate = new Date(premium.due_date);
    const now = new Date();
    return dueDate < now ? 'overdue' : 'pending';
  };

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-lg p-6 w-full max-w-4xl max-h-screen overflow-y-auto">
        <div className="flex justify-between items-center mb-4">
          <h2 className="text-xl font-bold">Premium History - {policy.provider}</h2>
          <button
            onClick={onClose}
            className="text-gray-500 hover:text-gray-700 text-2xl"
          >
            ×
          </button>
        </div>

        {loading ? (
          <div className="text-center py-8">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600 mx-auto"></div>
            <p className="mt-2 text-gray-600">Loading premiums...</p>
          </div>
        ) : (
          <div className="space-y-3">
            {premiums.map((premium) => {
              const status = getPremiumStatus(premium);
              return (
                <div key={premium.id} className="border rounded-lg p-4 flex justify-between items-center">
                  <div className="flex-1">
                    <div className="flex items-center space-x-4">
                      <div>
                        <p className="font-medium">Due: {formatDate(premium.due_date)}</p>
                        <p className="text-sm text-gray-600">Amount: ₹{premium.amount.toLocaleString()}</p>
                        {premium.paid_date && (
                          <p className="text-sm text-green-600">Paid: {formatDate(premium.paid_date)}</p>
                        )}
                      </div>
                      <span className={`px-3 py-1 rounded-full text-xs font-medium ${getStatusColor(status)}`}>
                        {status.charAt(0).toUpperCase() + status.slice(1)}
                      </span>
                    </div>
                  </div>
                  {status !== 'paid' && (
                    <button
                      onClick={() => markPremiumPaid(premium.id)}
                      className="bg-green-600 text-white px-4 py-2 rounded-md hover:bg-green-700 transition text-sm"
                    >
                      Mark as Paid
                    </button>
                  )}
                </div>
              );
            })}
          </div>
        )}

        <div className="mt-6 p-4 bg-blue-50 rounded-lg">
          <h3 className="font-medium text-blue-900 mb-2">💡 Payment History Tips:</h3>
          <ul className="text-sm text-blue-800 space-y-1">
            <li>• Click "Mark as Paid" for premiums you've already paid</li>
            <li>• This will update your dashboard and reduce overdue count</li>
            <li>• Green = Paid, Yellow = Upcoming, Red = Overdue</li>
          </ul>
        </div>
      </div>
    </div>
  );
};

// Policy Card Component
const PolicyCard = ({ policy, onEdit, onDelete, onPaymentClick, onViewPremiums }) => {
  const getStatusColor = (status) => {
    switch (status) {
      case 'active': return 'bg-green-100 text-green-800';
      case 'lapsed': return 'bg-red-100 text-red-800';
      case 'completed': return 'bg-blue-100 text-blue-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  const getPaymentStatusColor = (paymentStatus) => {
    switch (paymentStatus) {
      case 'current': return 'bg-green-100 text-green-800 border-green-200';
      case 'due_soon': return 'bg-yellow-100 text-yellow-800 border-yellow-200';
      case 'in_grace_period': return 'bg-orange-100 text-orange-800 border-orange-200';
      case 'lapsed': return 'bg-red-100 text-red-800 border-red-200';
      default: return 'bg-gray-100 text-gray-800 border-gray-200';
    }
  };

  const getPaymentStatusIcon = (paymentStatus) => {
    switch (paymentStatus) {
      case 'current': return '✅';
      case 'due_soon': return '⏰';
      case 'in_grace_period': return '⚠️';
      case 'lapsed': return '🚨';
      default: return 'ℹ️';
    }
  };

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString('en-IN');
  };

  const formatDateTime = (dateString) => {
    const date = new Date(dateString);
    return {
      date: date.toLocaleDateString('en-IN'),
      time: date.toLocaleTimeString('en-IN', { hour: '2-digit', minute: '2-digit' })
    };
  };

  const getDaysUntilEnd = (endDate) => {
    const end = new Date(endDate);
    const now = new Date();
    const diffTime = end - now;
    const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));
    return diffDays;
  };

  const daysUntilEnd = getDaysUntilEnd(policy.end_date);
  const paymentInfo = policy.payment_info || {};

  return (
    <div className="bg-white rounded-lg shadow-md p-6 border-l-4 border-blue-500">
      <div className="flex justify-between items-start mb-4">
        <div>
          <h3 className="text-lg font-semibold text-gray-900">{policy.provider}</h3>
          <p className="text-sm text-gray-600">#{policy.policy_number}</p>
        </div>
        <span className={`px-2 py-1 rounded-full text-xs font-medium ${getStatusColor(policy.status)}`}>
          {policy.status.charAt(0).toUpperCase() + policy.status.slice(1)}
        </span>
      </div>

      <div className="grid grid-cols-2 gap-4 mb-4">
        <div>
          <p className="text-xs text-gray-500">Premium Amount</p>
          <p className="font-medium">₹{policy.premium_amount.toLocaleString()}</p>
        </div>
        <div>
          <p className="text-xs text-gray-500">Frequency</p>
          <p className="font-medium capitalize">{policy.premium_frequency.replace('_', ' ')}</p>
        </div>
        <div>
          <p className="text-xs text-gray-500">Start Date</p>
          <p className="font-medium">{formatDate(policy.start_date)}</p>
        </div>
        <div>
          <p className="text-xs text-gray-500">End Date</p>
          <p className="font-medium">{formatDate(policy.end_date)}</p>
        </div>
      </div>

      {/* Next Payment Information */}
      {paymentInfo.next_payment_date && (
        <div className={`mb-4 p-3 rounded-lg border-2 ${getPaymentStatusColor(paymentInfo.payment_status)}`}>
          <div className="flex items-center justify-between mb-2">
            <h4 className="font-semibold text-sm flex items-center">
              {getPaymentStatusIcon(paymentInfo.payment_status)}
              <span className="ml-1">Next Payment</span>
            </h4>
            <span className="text-xs font-medium">
              {paymentInfo.payment_status === 'current' && 'Current'}
              {paymentInfo.payment_status === 'due_soon' && `Due in ${paymentInfo.days_until_due} days`}
              {paymentInfo.payment_status === 'in_grace_period' && 'Grace Period'}
              {paymentInfo.payment_status === 'lapsed' && 'Lapsed'}
            </span>
          </div>
          
          <div className="space-y-1 text-sm">
            <div className="flex justify-between">
              <span>Due Date:</span>
              <span className="font-medium">{formatDate(paymentInfo.next_payment_date)}</span>
            </div>
            <div className="flex justify-between">
              <span>Amount:</span>
              <span className="font-medium">₹{paymentInfo.next_payment_amount?.toLocaleString()}</span>
            </div>
            <div className="flex justify-between">
              <span>Grace Period:</span>
              <span className="font-medium">{paymentInfo.grace_period_days} days</span>
            </div>
            <div className="flex justify-between items-center">
              <span>Final Deadline:</span>
              <span className="font-medium text-red-600">{formatDate(paymentInfo.absolute_deadline)}</span>
            </div>
            
            {paymentInfo.is_in_grace_period && (
              <div className="mt-2 p-2 bg-orange-50 rounded text-xs text-orange-800">
                ⚠️ You're in the grace period! Pay before deadline to avoid policy lapse.
                <br />
                <strong>{paymentInfo.days_until_deadline} days remaining</strong>
              </div>
            )}
            
            {paymentInfo.payment_status === 'due_soon' && paymentInfo.days_until_due <= 3 && (
              <div className="mt-2 p-2 bg-yellow-50 rounded text-xs text-yellow-800">
                ⏰ Payment due very soon! Consider paying early to avoid late fees.
              </div>
            )}
          </div>
        </div>
      )}

      {!paymentInfo.next_payment_date && daysUntilEnd > 0 && (
        <div className="mb-4 p-2 bg-green-50 rounded-md">
          <p className="text-sm text-green-800">
            ✅ All premiums paid! Policy active until {formatDate(policy.end_date)}
          </p>
        </div>
      )}

      {daysUntilEnd > 0 && daysUntilEnd <= 90 && (
        <div className="mb-4 p-2 bg-blue-50 rounded-md">
          <p className="text-sm text-blue-800">
            ℹ️ {daysUntilEnd} days until maturity
          </p>
        </div>
      )}

      <div className="flex space-x-2">
        <button
          onClick={() => onViewPremiums(policy)}
          className="flex-1 bg-purple-600 text-white py-2 px-4 rounded-md hover:bg-purple-700 transition text-sm"
        >
          📅 Premium History
        </button>
        {policy.payment_portal_url && (
          <button
            onClick={() => onPaymentClick(policy.payment_portal_url)}
            className="bg-green-600 text-white py-2 px-4 rounded-md hover:bg-green-700 transition text-sm"
          >
            💳 Pay
          </button>
        )}
        <button
          onClick={() => onEdit(policy)}
          className="bg-blue-600 text-white py-2 px-4 rounded-md hover:bg-blue-700 transition text-sm"
        >
          ✏️
        </button>
        <button
          onClick={() => onDelete(policy.id)}
          className="bg-red-600 text-white py-2 px-4 rounded-md hover:bg-red-700 transition text-sm"
        >
          🗑️
        </button>
      </div>
    </div>
  );
};

// Dashboard Component
const Dashboard = ({ dashboardData }) => {
  if (!dashboardData) return null;

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
      <div className="bg-white rounded-lg shadow-md p-6">
        <div className="flex items-center">
          <div className="p-3 rounded-full bg-blue-100">
            <span className="text-2xl">📋</span>
          </div>
          <div className="ml-4">
            <p className="text-sm text-gray-500">Total Policies</p>
            <p className="text-2xl font-bold text-gray-900">{dashboardData.total_policies}</p>
          </div>
        </div>
      </div>

      <div className="bg-white rounded-lg shadow-md p-6">
        <div className="flex items-center">
          <div className="p-3 rounded-full bg-green-100">
            <span className="text-2xl">✅</span>
          </div>
          <div className="ml-4">
            <p className="text-sm text-gray-500">Active Policies</p>
            <p className="text-2xl font-bold text-green-600">{dashboardData.active_policies}</p>
          </div>
        </div>
      </div>

      <div className="bg-white rounded-lg shadow-md p-6">
        <div className="flex items-center">
          <div className="p-3 rounded-full bg-yellow-100">
            <span className="text-2xl">⏰</span>
          </div>
          <div className="ml-4">
            <p className="text-sm text-gray-500">Upcoming Premiums</p>
            <p className="text-2xl font-bold text-yellow-600">{dashboardData.upcoming_premiums}</p>
          </div>
        </div>
      </div>

      <div className="bg-white rounded-lg shadow-md p-6">
        <div className="flex items-center">
          <div className="p-3 rounded-full bg-red-100">
            <span className="text-2xl">🚨</span>
          </div>
          <div className="ml-4">
            <p className="text-sm text-gray-500">Overdue Premiums</p>
            <p className="text-2xl font-bold text-red-600">{dashboardData.overdue_premiums}</p>
          </div>
        </div>
      </div>
    </div>
  );
};

function App() {
  const [policies, setPolicies] = useState([]);
  const [dashboardData, setDashboardData] = useState(null);
  const [showPolicyForm, setShowPolicyForm] = useState(false);
  const [editingPolicy, setEditingPolicy] = useState(null);
  const [showPremiumHistory, setShowPremiumHistory] = useState(false);
  const [selectedPolicy, setSelectedPolicy] = useState(null);
  const [loading, setLoading] = useState(true);

  const fetchData = async () => {
    try {
      setLoading(true);
      const [dashboardResponse, policiesResponse] = await Promise.all([
        axios.get(`${API}/dashboard`),
        axios.get(`${API}/policies`)
      ]);
      
      setDashboardData(dashboardResponse.data);
      setPolicies(policiesResponse.data);
    } catch (error) {
      console.error('Error fetching data:', error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  const handleAddPolicy = () => {
    setEditingPolicy(null);
    setShowPolicyForm(true);
  };

  const handleEditPolicy = (policy) => {
    setEditingPolicy(policy);
    setShowPolicyForm(true);
  };

  const handleDeletePolicy = async (policyId) => {
    if (window.confirm('Are you sure you want to delete this policy?')) {
      try {
        await axios.delete(`${API}/policies/${policyId}`);
        fetchData();
      } catch (error) {
        console.error('Error deleting policy:', error);
        alert('Error deleting policy. Please try again.');
      }
    }
  };

  const handlePolicyFormSave = () => {
    setShowPolicyForm(false);
    setEditingPolicy(null);
    fetchData();
  };

  const handlePaymentClick = (url) => {
    window.open(url, '_blank');
  };

  const handleViewPremiums = (policy) => {
    setSelectedPolicy(policy);
    setShowPremiumHistory(true);
  };

  const handleClosePremiumHistory = () => {
    setShowPremiumHistory(false);
    setSelectedPolicy(null);
    fetchData(); // Refresh data when closing to update dashboard
  };

  const handleNotificationClick = (notification) => {
    // Handle notification click - could navigate to specific policy or show details
    console.log('Notification clicked:', notification);
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading your policies...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <NotificationManager onNotificationClick={handleNotificationClick} />
      
      <header className="bg-white shadow-sm">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-6">
            <div>
              <h1 className="text-3xl font-bold text-gray-900">PolicyPal</h1>
              <p className="text-gray-600">Manage your insurance policies effortlessly</p>
            </div>
            <button
              onClick={handleAddPolicy}
              className="bg-blue-600 text-white px-6 py-2 rounded-md hover:bg-blue-700 transition flex items-center space-x-2"
            >
              <span>➕</span>
              <span>Add Policy</span>
            </button>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <Dashboard dashboardData={dashboardData} />

        <div className="flex justify-between items-center mb-6">
          <h2 className="text-xl font-semibold text-gray-900">Your Policies</h2>
          <div className="text-sm text-gray-500">
            {policies.length} {policies.length === 1 ? 'policy' : 'policies'}
          </div>
        </div>

        {policies.length === 0 ? (
          <div className="bg-white rounded-lg shadow-md p-12 text-center">
            <div className="text-6xl mb-4">📋</div>
            <h3 className="text-xl font-medium text-gray-900 mb-2">No policies yet</h3>
            <p className="text-gray-600 mb-6">
              Add your first insurance policy to start tracking premiums and get reminders.
            </p>
            <button
              onClick={handleAddPolicy}
              className="bg-blue-600 text-white px-6 py-3 rounded-md hover:bg-blue-700 transition"
            >
              Add Your First Policy
            </button>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {policies.map((policy) => (
              <PolicyCard
                key={policy.id}
                policy={policy}
                onEdit={handleEditPolicy}
                onDelete={handleDeletePolicy}
                onPaymentClick={handlePaymentClick}
                onViewPremiums={handleViewPremiums}
              />
            ))}
          </div>
        )}
      </main>

      {showPolicyForm && (
        <PolicyForm
          policy={editingPolicy}
          onSave={handlePolicyFormSave}
          onCancel={() => setShowPolicyForm(false)}
        />
      )}

      {showPremiumHistory && selectedPolicy && (
        <PremiumHistory
          policy={selectedPolicy}
          onClose={handleClosePremiumHistory}
        />
      )}
    </div>
  );
}

export default App;