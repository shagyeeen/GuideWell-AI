import axios from 'axios'

// API base URL - uses proxy in development
const API_URL = '/api'

// Create axios instance with defaults
const api = axios.create({
    baseURL: API_URL,
    timeout: 120000,  // 2 minutes for LLM responses
    headers: {
        'Content-Type': 'application/json'
    }
})

// ========== Groundwater API ==========

/**
 * Get all groundwater data
 */
export async function getAllGroundwaterData(limit = 100, offset = 0) {
    const response = await api.get('/groundwater/', {
        params: { limit, offset }
    })
    return response.data
}

/**
 * Get list of all districts
 */
export async function getDistricts() {
    const response = await api.get('/groundwater/districts')
    return response.data
}

/**
 * Get groundwater data for a specific district
 */
export async function getGroundwaterByDistrict(district) {
    const response = await api.get(`/groundwater/district/${encodeURIComponent(district)}`)
    return response.data
}

/**
 * Get summary statistics for a district
 */
export async function getDistrictSummary(district) {
    const response = await api.get(`/groundwater/district/${encodeURIComponent(district)}/summary`)
    return response.data
}

/**
 * Search locations by query
 */
export async function searchLocations(query) {
    const response = await api.get('/groundwater/search', {
        params: { q: query }
    })
    return response.data
}

/**
 * Get groundwater data by coordinates
 */
export async function getByCoordinates(latitude, longitude) {
    const response = await api.post('/groundwater/by-coordinates', {
        latitude,
        longitude
    })
    return response.data
}

/**
 * Get historical trends for a district
 */
export async function getTrends(district, location = null) {
    const response = await api.get(`/groundwater/trends/${encodeURIComponent(district)}`, {
        params: location ? { location } : {}
    })
    return response.data
}

// ========== Chat API ==========

/**
 * Send a chat message to the AI
 */
export async function sendChatMessage(message, location = null, district = null) {
    const response = await api.post('/chat/', {
        message,
        location,
        district
    })
    return response.data
}

/**
 * Check chat service health
 */
export async function getChatHealth() {
    const response = await api.get('/chat/health')
    return response.data
}

// ========== Status API ==========

/**
 * Get API status
 */
export async function getApiStatus() {
    const response = await api.get('/status')
    return response.data
}

/**
 * Health check
 */
export async function healthCheck() {
    const response = await api.get('/health')
    return response.data
}

export default api
