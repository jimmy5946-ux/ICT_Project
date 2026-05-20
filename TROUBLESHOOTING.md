#### Issue: venv Not Activating in run\_all.bat

#### 

#### What went wrong:

#### Double-clicking run\_all.bat opened two terminal windows that immediately closed with an error. The issue was that the .bat file was calling uvicorn and python directly, but these commands were only available inside the virtual environment.

#### What I tried:

#### I tried adding python -m uvicorn instead of just uvicorn, but it still failed because the venv was not activated.

#### How I fixed it:

#### I updated the .bat file to explicitly activate the venv before running each command:

