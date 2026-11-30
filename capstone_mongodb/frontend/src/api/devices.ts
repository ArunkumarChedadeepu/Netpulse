import { apiGet, apiPatch, apiPost } from './client'

export type DeviceType = 'router' | 'switch' | 'server'
export type DeviceStatus = 'online' | 'offline'

export interface Device {
  device_id: string
  name: string
  device_type: DeviceType
  ip_address: string
  status: DeviceStatus
  location: string | null
}

export interface NewDevice {
  device_id: string
  name: string
  device_type: DeviceType
  ip_address: string
  status: DeviceStatus
  location: string | null
}

export interface Alert {
  device_id: string
  message: string
  timestamp: string
}

export interface Health {
  status: string
}

export function getDevices(): Promise<Device[]> {
  return apiGet<Device[]>('/devices')
}

export function createDevice(device: NewDevice): Promise<Device> {
  return apiPost<Device>('/devices', device)
}

export function updateDeviceStatus(
  deviceId: string,
  status: DeviceStatus,
): Promise<Device> {
  return apiPatch<Device>(
    `/devices/${encodeURIComponent(deviceId)}/status`,
    { status },
  )
}

export function getAlerts(): Promise<Alert[]> {
  return apiGet<Alert[]>('/alerts')
}

export function getHealth(): Promise<Health> {
  return apiGet<Health>('/health')
}
