import React from 'react';
import { createBottomTabNavigator } from '@react-navigation/bottom-tabs';
import { createStackNavigator } from '@react-navigation/stack';
import { TimetableScreen } from '../screens/TimetableScreen';
import { AddEventScreen } from '../screens/AddEventScreen';
import { SuggestionsScreen } from '../screens/SuggestionsScreen';
import { ShareScreen } from '../screens/ShareScreen';
import { SettingsScreen } from '../screens/SettingsScreen';

const Tab = createBottomTabNavigator();
const Stack = createStackNavigator();

function MainTabs() {
  return (
    <Tab.Navigator
      screenOptions={{
        headerShown: false,
        tabBarStyle: {
          backgroundColor: '#fff',
          borderTopWidth: 1,
          borderTopColor: '#e0e0e0',
        },
      }}
    >
      <Tab.Screen 
        name="Timetable" 
        component={TimetableScreen}
        options={{
          tabBarLabel: 'Schedule',
        }}
      />
      <Tab.Screen 
        name="AddEvent" 
        component={AddEventScreen}
        options={{
          tabBarLabel: 'Add Event',
        }}
      />
      <Tab.Screen 
        name="Suggestions" 
        component={SuggestionsScreen}
        options={{
          tabBarLabel: 'Suggestions',
        }}
      />
      <Tab.Screen 
        name="Share" 
        component={ShareScreen}
        options={{
          tabBarLabel: 'Share',
        }}
      />
      <Tab.Screen 
        name="Settings" 
        component={SettingsScreen}
        options={{
          tabBarLabel: 'Settings',
        }}
      />
    </Tab.Navigator>
  );
}

export function AppNavigator() {
  return (
    <Stack.Navigator screenOptions={{ headerShown: false }}>
      <Stack.Screen name="Main" component={MainTabs} />
    </Stack.Navigator>
  );
}