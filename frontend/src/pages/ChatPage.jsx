/**
 * Chat Page Component
 * 
 * Full-page wrapper for the chatbot interface.
 * Can be accessed via route /chat
 */

import React, { useState, useEffect } from 'react';
import Chatbot from '../components/Chatbot';
import './ChatPage.css';

const ChatPage = () => {
  const [userProfile, setUserProfile] = useState(null);
  const [showProfileForm, setShowProfileForm] = useState(true);

  // Try to load profile from localStorage
  useEffect(() => {
    const savedProfile = localStorage.getItem('userProfile');
    if (savedProfile) {
      try {
        const profile = JSON.parse(savedProfile);
        setUserProfile(profile);
        setShowProfileForm(false);
      } catch (e) {
        console.error('Failed to parse saved profile:', e);
      }
    }
  }, []);

  const handleProfileSubmit = (e) => {
    e.preventDefault();
    const formData = new FormData(e.target);
    
    const profile = {
      userId: formData.get('userId') || `user_${Date.now()}`,
      gpa: parseFloat(formData.get('gpa')) || null,
      gre: parseInt(formData.get('gre')) || null,
      toefl: parseInt(formData.get('toefl')) || null,
      preferred_countries: formData.get('countries')?.split(',').map(c => c.trim()).filter(Boolean) || [],
      field: formData.get('field') || '',
    };

    // Save to localStorage
    localStorage.setItem('userProfile', JSON.stringify(profile));
    
    setUserProfile(profile);
    setShowProfileForm(false);
  };

  const handleEditProfile = () => {
    setShowProfileForm(true);
  };

  const handleSkipProfile = () => {
    const basicProfile = {
      userId: `user_${Date.now()}`,
    };
    setUserProfile(basicProfile);
    setShowProfileForm(false);
  };

  if (showProfileForm) {
    return (
      <div className="chat-page">
        <div className="profile-form-container">
          <h2>📋 Set Your Profile (Optional)</h2>
          <p>Providing your profile helps the chatbot give more personalized recommendations.</p>
          
          <form onSubmit={handleProfileSubmit} className="profile-form">
            <div className="form-group">
              <label htmlFor="userId">User ID (optional)</label>
              <input
                type="text"
                id="userId"
                name="userId"
                placeholder="e.g., john_doe"
                defaultValue={userProfile?.userId || ''}
              />
            </div>

            <div className="form-group">
              <label htmlFor="gpa">GPA (on 4.0 or 10.0 scale)</label>
              <input
                type="number"
                id="gpa"
                name="gpa"
                step="0.01"
                min="0"
                max="10"
                placeholder="e.g., 3.5 or 8.5"
                defaultValue={userProfile?.gpa || ''}
              />
            </div>

            <div className="form-group">
              <label htmlFor="gre">GRE Score (Total Verbal + Quantitative)</label>
              <input
                type="number"
                id="gre"
                name="gre"
                min="260"
                max="340"
                placeholder="e.g., 320"
                defaultValue={userProfile?.gre || ''}
              />
            </div>

            <div className="form-group">
              <label htmlFor="toefl">TOEFL/IELTS Score</label>
              <input
                type="number"
                id="toefl"
                name="toefl"
                placeholder="e.g., 105 (TOEFL) or 7.5 (IELTS)"
                defaultValue={userProfile?.toefl || ''}
              />
            </div>

            <div className="form-group">
              <label htmlFor="countries">Preferred Countries (comma-separated)</label>
              <input
                type="text"
                id="countries"
                name="countries"
                placeholder="e.g., USA, Canada, UK"
                defaultValue={userProfile?.preferred_countries?.join(', ') || ''}
              />
            </div>

            <div className="form-group">
              <label htmlFor="field">Field of Interest</label>
              <input
                type="text"
                id="field"
                name="field"
                placeholder="e.g., Computer Science"
                defaultValue={userProfile?.field || ''}
              />
            </div>

            <div className="form-actions">
              <button type="submit" className="btn-primary">
                Save & Start Chat
              </button>
              <button type="button" onClick={handleSkipProfile} className="btn-secondary">
                Skip for Now
              </button>
            </div>
          </form>
        </div>
      </div>
    );
  }

  return (
    <div className="chat-page">
      {userProfile && (
        <button onClick={handleEditProfile} className="edit-profile-btn" title="Edit Profile">
          ⚙️
        </button>
      )}
      <Chatbot userProfile={userProfile} />
    </div>
  );
};

export default ChatPage;
