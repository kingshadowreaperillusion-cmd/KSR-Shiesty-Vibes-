import axios from 'axios';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api/hub`;

// App Hub API
export const hubAPI = {
  // Apps
  listApps: async (params = {}) => {
    const response = await axios.get(`${API}/apps`, { params });
    return response.data;
  },
  
  getApp: async (appId) => {
    const response = await axios.get(`${API}/apps/${appId}`);
    return response.data;
  },
  
  createApp: async (appData) => {
    const response = await axios.post(`${API}/apps`, appData);
    return response.data;
  },
  
  updateApp: async (appId, appData) => {
    const response = await axios.put(`${API}/apps/${appId}`, appData);
    return response.data;
  },
  
  deleteApp: async (appId) => {
    const response = await axios.delete(`${API}/apps/${appId}`);
    return response.data;
  },
  
  getMyApps: async () => {
    const response = await axios.get(`${API}/my-apps`);
    return response.data;
  },
  
  getMyPurchases: async () => {
    const response = await axios.get(`${API}/my-purchases`);
    return response.data;
  },
  
  getCategories: async () => {
    const response = await axios.get(`${API}/categories`);
    return response.data;
  },
  
  // Stripe Payments
  createStripeCheckout: async (appId, tierId, originUrl) => {
    const response = await axios.post(`${API}/payments/stripe/checkout`, {
      app_id: appId,
      tier_id: tierId,
      origin_url: originUrl
    });
    return response.data;
  },
  
  getStripeStatus: async (sessionId) => {
    const response = await axios.get(`${API}/payments/stripe/status/${sessionId}`);
    return response.data;
  },
  
  // PayPal Payments
  createPayPalOrder: async (appId, tierId, originUrl) => {
    const response = await axios.post(`${API}/payments/paypal/create-order`, {
      app_id: appId,
      tier_id: tierId,
      origin_url: originUrl
    });
    return response.data;
  },
  
  capturePayPalOrder: async (orderId, paypalOrderId) => {
    const response = await axios.post(`${API}/payments/paypal/capture`, {
      order_id: orderId,
      paypal_order_id: paypalOrderId
    });
    return response.data;
  },
  
  // Coinbase Payments
  createCoinbaseCharge: async (appId, tierId, originUrl) => {
    const response = await axios.post(`${API}/payments/coinbase/create-charge`, {
      app_id: appId,
      tier_id: tierId,
      origin_url: originUrl
    });
    return response.data;
  },
  
  getCoinbaseStatus: async (chargeId) => {
    const response = await axios.get(`${API}/payments/coinbase/status/${chargeId}`);
    return response.data;
  }
};

export default hubAPI;
