const API_BASE_URL = '/api';

// Upload a PowerPoint presentation
export const uploadPresentation = async (file) => {
    const formData = new FormData();
    formData.append('file', file);

    const response = await fetch(`${API_BASE_URL}/ppt/extract`, {
        method: 'POST',
        body: formData,
    });

    const responseText = await response.text();

    let data;

    try {
        data = responseText ? JSON.parse(responseText) : null;
    } catch {
        throw new Error(
            `Backend returned an invalid response. HTTP Status: ${response.status}. Response: ${responseText.slice(0, 300)}`
        );
    }

    if (!response.ok) {
        throw new Error(
            data?.detail || `Upload failed. HTTP Status: ${response.status}`
        );
    }

    if (!data) {
        throw new Error(
            `Backend returned an empty response. HTTP Status: ${response.status}`
        );
    }

    return data;
};

// Evaluate a presentation
export const evaluatePresentation = async (presentationId) => {
    const response = await fetch(
        `${API_BASE_URL}/ppt/evaluate/${presentationId}`,
        {
            method: 'POST',
        }
    );

    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.detail || 'Evaluation failed');
    }

    return data;
};

// Get evaluation results
export const getEvaluation = async (evaluationId) => {
    const response = await fetch(
        `${API_BASE_URL}/evaluations/${evaluationId}`
    );

    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.detail || 'Failed to fetch evaluation');
    }

    return data;
};