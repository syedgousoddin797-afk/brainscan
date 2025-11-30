# MongoDB Atlas Setup Guide for BrainScan Application

## Step 1: Create a Cluster (Free Tier)

1. **Go to MongoDB Atlas**: https://cloud.mongodb.com/
2. **Sign in** with your account
3. Click **"Build a Database"** or **"Create"**
4. Select **M0 FREE** tier (512 MB storage - perfect for development)
5. Choose a **Cloud Provider & Region** (pick one closest to you):
   - AWS, Google Cloud, or Azure
   - Select region (e.g., us-east-1, eu-west-1)
6. **Cluster Name**: Leave default or name it `brainscan-cluster`
7. Click **"Create Deployment"**

## Step 2: Create Database User

After cluster creation, you'll see a security setup:

1. **Create a Database User**:
   - Username: `brainscan_user` (or any name you prefer)
   - Password: Click **"Autogenerate Secure Password"** 
   - **IMPORTANT**: Copy and save this password! You'll need it.
   - Or create your own password (at least 8 characters)
   
2. Click **"Create Database User"**

## Step 3: Set Up Network Access

1. **Add IP Address**:
   - Click **"Add My Current IP Address"** (for development)
   - Or click **"Allow Access from Anywhere"** (0.0.0.0/0) for testing
     - Description: `Development Access`
   
2. Click **"Add Entry"** or **"Finish and Close"**

## Step 4: Get Connection String

1. Click **"Connect"** button on your cluster
2. Choose **"Drivers"** (or "Connect your application")
3. Select:
   - Driver: **Python**
   - Version: **3.12 or later**
4. **Copy the connection string** - it looks like:
   ```
   mongodb+srv://brainscan_user:<password>@cluster0.xxxxx.mongodb.net/?retryWrites=true&w=majority
   ```

5. **Important**: Replace `<password>` with your actual password (the one you copied)

## Step 5: Update Your Application

### Option A: Update .env file (Recommended)

1. Open the file: `c:\Users\syedaman\Desktop\brainscan\.env`

2. Replace the MONGO_URI line with your connection string:
   ```env
   MONGO_URI=mongodb+srv://brainscan_user:YOUR_ACTUAL_PASSWORD@cluster0.xxxxx.mongodb.net/brainscan_db?retryWrites=true&w=majority
   ```

3. **Add the database name** `brainscan_db` before the `?` in the URL:
   ```
   mongodb+srv://brainscan_user:PASSWORD@cluster0.xxxxx.mongodb.net/brainscan_db?retryWrites=true&w=majority
   ```

### Example:
If your password is `Abc123xyz` and cluster is `cluster0.ab1cd.mongodb.net`:
```env
MONGO_URI=mongodb+srv://brainscan_user:Abc123xyz@cluster0.ab1cd.mongodb.net/brainscan_db?retryWrites=true&w=majority
```

## Step 6: Initialize the Database

After updating `.env`:

1. **Stop the running Flask app** (Press Ctrl+C in the terminal)

2. **Initialize the database**:
   ```powershell
   python init_db.py
   ```

3. **Run the application**:
   ```powershell
   python run.py
   ```

4. **Open browser**: http://127.0.0.1:8000

## Step 7: Test the Connection

Try logging in with default credentials:
- **Doctor**: email: `doctor@clinic.com` password: `doctor123`
- **Patient**: email: `patient@test.com` password: `patient123`

If login works, your MongoDB connection is successful! 🎉

## Troubleshooting

### Error: "Authentication failed"
- Double-check your username and password in the connection string
- Make sure you replaced `<password>` with actual password
- Ensure no special characters are causing issues (URL encode if needed)

### Error: "Connection timeout"
- Check your IP whitelist in MongoDB Atlas Network Access
- Try adding 0.0.0.0/0 (allow all) for testing
- Check your firewall/antivirus

### Error: "ServerSelectionTimeoutError"
- Verify the connection string is correct
- Check internet connection
- Ensure the cluster is active (not paused)

## MongoDB Atlas Dashboard Features

Once connected, you can:
- **Browse Collections**: Click "Browse Collections" to see your data
- **View Metrics**: Monitor database usage
- **Create Indexes**: Optimize query performance
- **Set Up Backups**: Free tier includes basic backup

## Security Best Practices

For production:
1. **Use strong passwords** (generate secure password)
2. **Whitelist only specific IPs** (not 0.0.0.0/0)
3. **Enable MongoDB authentication**
4. **Use environment variables** (never commit .env to git)
5. **Regular backups**

## Need Help?

If you encounter issues:
1. Check MongoDB Atlas documentation: https://docs.atlas.mongodb.com/
2. Verify connection string format
3. Test connection in MongoDB Compass (free GUI tool)

---

**Next Steps After Setup:**
1. Test login functionality
2. Register a new patient
3. Upload MRI image (after training/uploading model)
4. Generate PDF reports

Good luck! 🚀
