import axios from 'axios'

const request = axios.create({
    baseURL: 'http://localhost:8000/api',
    timeout: 10000,
    headers: {
    'Content-Type': 'application/json;charset=utf-8'
    }
})

request.interceptors.response.use(
    (response) => {
        return response.data
    },
    (error) => {
        if(error.response.status === 400 || error.response.status === 401) {
            console.log(error.response)
        }
        return Promise.reject(error)
    }
)

export default request
