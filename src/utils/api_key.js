// config.js
export const API_CONFIG = {
  baseUrl: process.env.REACT_APP_API_URL || 'http://localhost:5000',
  apiKey: process.env.REACT_APP_API_KEY // Store in .env file
};

// emailService.js
import { API_CONFIG } from './config';

export const sendEmailWithFile = async (file, toEmail, subject, message) => {
  try {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('toEmail', toEmail);
    formData.append('subject', subject);
    formData.append('message', message);

    const response = await fetch(`${API_CONFIG.baseUrl}/api/send-email`, {
      method: 'POST',
      headers: {
        'X-API-Key': API_CONFIG.apiKey, // API Key in header
      },
      body: formData,
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.error || 'Failed to send email');
    }

    return data;
  } catch (error) {
    console.error('Error sending email:', error);
    throw error;
  }
};