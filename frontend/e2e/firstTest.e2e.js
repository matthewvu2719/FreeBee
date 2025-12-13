describe('Gator Time App', () => {
  beforeAll(async () => {
    await device.launchApp();
  });

  beforeEach(async () => {
    await device.reloadReactNative();
  });

  it('should show the timetable screen', async () => {
    await expect(element(by.text('Timetable'))).toBeVisible();
  });

  it('should navigate between tabs', async () => {
    await element(by.text('Add Event')).tap();
    await expect(element(by.text('Add Event'))).toBeVisible();
    
    await element(by.text('Suggestions')).tap();
    await expect(element(by.text('Suggestions'))).toBeVisible();
  });
});