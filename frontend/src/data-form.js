import { useState } from 'react';
import {
    Box,
    TextField,
    Button,
    Typography,
} from '@mui/material';
import axios from 'axios';

const endpointMapping = {
    'Notion': 'notion',
    'Airtable': 'airtable',
    'HubSpot': 'hubspot'
};

export const DataForm = ({ integrationType, credentials }) => {
    const [loadedData, setLoadedData] = useState(null);
    const endpoint = endpointMapping[integrationType];

    const handleLoad = async () => {
        try {
            const formData = new FormData();
            formData.append('credentials', JSON.stringify(credentials));
            const response = await axios.post(`http://localhost:8000/integrations/${endpoint}/load`, formData);
            const data = response.data;
            setLoadedData(data);
        } catch (e) {
            alert(e?.response?.data?.detail);
        }
    }

    return (
        <Box display='flex' justifyContent='center' alignItems='center' flexDirection='column' width='100%'>
            <Box display='flex' flexDirection='column' width='100%'>
                <Box sx={{ mt: 2 }}>
                    <Typography variant="h6">Contacts</Typography>
                    {loadedData && loadedData.length > 0 ? (
                        loadedData.map(contact => (
                            <Box key={contact.id} sx={{ p: 1, borderBottom: '1px solid gray' }}>
                                <Typography>Name: {contact.name}</Typography>
                                <Typography>Email: {contact.email}</Typography>
                            </Box>
                        ))
                    ) : (
                        <Typography>No contacts found.</Typography>
                    )}
                </Box>
                <Button
                    onClick={handleLoad}
                    sx={{mt: 2}}
                    variant='contained'
                >
                    Load Data
                </Button>
                <Button
                    onClick={() => setLoadedData(null)}
                    sx={{mt: 1}}
                    variant='contained'
                >
                    Clear Data
                </Button>
            </Box>
        </Box>
    );
}
